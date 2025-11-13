"""
Authentication API Router
Endpoints for user registration, login, refresh, logout.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from ...config import get_settings
from ...infrastructure.persistence.database import get_db
from ...infrastructure.persistence.repositories.user_repository_impl import UserRepositoryImpl
from ...application.use_cases.register_user import (
    RegisterUserUseCase,
    RegisterUserCommand,
    RegisterUserResult
)
from ...application.use_cases.authenticate_user import (
    AuthenticateUserUseCase,
    AuthenticateUserCommand,
    AuthenticateUserResult
)
from ...application.services.jwt_service import JWTService
from ...domain.exceptions.user_exceptions import (
    UserAlreadyExistsException,
    InvalidCredentialsException,
    AccountDisabledException
)
from ..schemas.auth_schema import (
    RegisterRequest,
    LoginRequest,
    AuthResponse,
    TokenResponse,
    RefreshTokenRequest,
    MessageResponse
)

# Router
router = APIRouter(prefix="/auth", tags=["Authentication"])

# Settings
settings = get_settings()

# JWT Service
jwt_service = JWTService(
    secret_key=settings.jwt_secret_key,
    algorithm=settings.jwt_algorithm,
    access_token_expire_minutes=settings.jwt_access_token_expire_minutes,
    refresh_token_expire_days=settings.jwt_refresh_token_expire_days
)


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
    description="Create a new user account (customer, vendor, or admin)"
)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user.
    
    Business Rules:
    - Email must be unique
    - Username must be unique
    - Password must meet strength requirements
    
    Returns:
        AuthResponse: Created user information
        
    Raises:
        409 Conflict: If email or username already exists
        400 Bad Request: If validation fails
    """
    try:
        # Create repository and use case
        repository = UserRepositoryImpl(db)
        use_case = RegisterUserUseCase(repository)
        
        # Map request to command
        command = RegisterUserCommand(
            email=request.email,
            username=request.username,
            password=request.password,
            first_name=request.first_name,
            last_name=request.last_name,
            role=request.role,
            phone=request.phone
        )
        
        # Execute use case
        result: RegisterUserResult = await use_case.execute(command)
        
        # Get full user to get timestamps
        user = await repository.find_by_id(result.user_id)
        
        # Map result to response
        return AuthResponse(
            id=str(result.user_id),
            email=result.email,
            username=result.username,
            first_name=result.first_name,
            last_name=result.last_name,
            role=result.role,
            is_active=result.is_active,
            is_verified=result.is_verified,
            created_at=user.created_at.isoformat()
        )
        
    except UserAlreadyExistsException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="User login",
    description="Authenticate user and return JWT tokens"
)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user and return JWT tokens.
    
    Business Rules:
    - Accept username or email
    - Verify password
    - Check account active
    - Rate limit: 5 attempts per 15 minutes
    
    Returns:
        TokenResponse: Access and refresh tokens
        
    Raises:
        401 Unauthorized: If credentials are invalid
        403 Forbidden: If account is disabled
        429 Too Many Requests: If too many failed attempts
    """
    try:
        # Create repository and use case
        repository = UserRepositoryImpl(db)
        use_case = AuthenticateUserUseCase(repository, jwt_service)
        
        # Map request to command
        command = AuthenticateUserCommand(
            username=request.username,
            password=request.password
        )
        
        # Execute use case
        result: AuthenticateUserResult = await use_case.execute(command)
        
        # Return response
        return TokenResponse(
            access_token=result.access_token,
            refresh_token=result.refresh_token,
            token_type=result.token_type,
            expires_in=result.expires_in
        )
        
    except InvalidCredentialsException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except AccountDisabledException as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="Get new access token using refresh token"
)
async def refresh_token(
    request: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token.
    
    TODO: Implement full refresh token logic
    - Verify refresh token
    - Generate new access token
    - Optionally rotate refresh token
    """
    try:
        # Decode refresh token
        payload = jwt_service.decode_token(request.refresh_token)
        
        # Verify token type
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )
        
        # Get user
        user_id = UUID(payload.get("sub"))
        repository = UserRepositoryImpl(db)
        user = await repository.find_by_id(user_id)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        # Generate new access token
        access_token = jwt_service.generate_access_token(
            user_id=str(user.id),
            username=user.username,
            email=str(user.email),
            role=str(user.role)
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=request.refresh_token,  # Keep same refresh token
            token_type="bearer",
            expires_in=1800
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )


@router.post(
    "/logout",
    response_model=MessageResponse,
    summary="User logout",
    description="Logout user (invalidate tokens - TODO: implement with Redis)"
)
async def logout():
    """
    Logout user.
    
    TODO: Implement token invalidation with Redis blacklist
    For now, just returns success message (client should discard tokens)
    """
    return MessageResponse(message="Successfully logged out")

