"""
Authenticate User Use Case
Handles user login with password verification and JWT token generation.
"""
from dataclasses import dataclass

from ...domain.repositories.user_repository import IUserRepository
from ...domain.exceptions.user_exceptions import (
    InvalidCredentialsException,
    AccountDisabledException
)
from ..services.jwt_service import JWTService


@dataclass
class AuthenticateUserCommand:
    """
    Command for user authentication.
    
    Input DTO for login.
    """
    username: str  # Can be username or email
    password: str


@dataclass
class AuthenticateUserResult:
    """
    Result of user authentication.
    
    Output DTO containing JWT tokens.
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 1800  # 30 minutes in seconds


class AuthenticateUserUseCase:
    """
    Use case for authenticating a user.
    
    Business Logic (from requirements):
    1. Normalize username (lowercase)
    2. Check login attempts (TODO: implement with Redis)
    3. Find user by username OR email
    4. Check account status (is_active)
    5. Verify password
    6. Reset login attempts (TODO: implement with Redis)
    7. Generate JWT tokens (access + refresh)
    8. Cache user session (TODO: implement with Redis)
    9. Update last_login timestamp
    10. Return tokens
    
    Example:
        use_case = AuthenticateUserUseCase(user_repository, jwt_service)
        command = AuthenticateUserCommand(
            username="johndoe",
            password="SecurePass123"
        )
        result = await use_case.execute(command)
    """
    
    def __init__(
        self,
        user_repository: IUserRepository,
        jwt_service: JWTService
    ):
        """
        Initialize use case with dependencies.
        
        Args:
            user_repository: Repository for user data access
            jwt_service: Service for JWT token generation
        """
        self.user_repository = user_repository
        self.jwt_service = jwt_service
    
    async def execute(self, command: AuthenticateUserCommand) -> AuthenticateUserResult:
        """
        Execute the authenticate user use case.
        
        Args:
            command: Authentication command with credentials
            
        Returns:
            AuthenticateUserResult: JWT tokens
            
        Raises:
            InvalidCredentialsException: If credentials are invalid
            AccountDisabledException: If account is disabled
        """
        # Step 1: Normalize username
        username = command.username.lower().strip()
        
        # Step 2: Check login attempts
        # TODO: Implement rate limiting with Redis
        # if await self.rate_limiter.check_attempts(username) >= 5:
        #     raise TooManyAttemptsException(...)
        
        # Step 3: Find user by username OR email
        user = await self.user_repository.find_by_username(username)
        if not user:
            # Try email
            user = await self.user_repository.find_by_email(username)
        
        if not user:
            # Don't reveal whether username exists
            # TODO: Increment login attempts in Redis
            raise InvalidCredentialsException("Sai username hoặc mật khẩu")
        
        # Step 4: Check account status
        if not user.is_active:
            raise AccountDisabledException(
                "Tài khoản đã bị vô hiệu hóa. Liên hệ admin."
            )
        
        # Step 5: Verify password
        if not user.password.verify(command.password):
            # TODO: Increment login attempts in Redis
            raise InvalidCredentialsException("Sai username hoặc mật khẩu")
        
        # Step 6: Reset login attempts
        # TODO: Reset attempts in Redis
        # await self.rate_limiter.reset_attempts(username)
        
        # Step 7: Generate JWT tokens
        access_token = self.jwt_service.generate_access_token(
            user_id=str(user.id),
            username=user.username,
            email=str(user.email),
            role=str(user.role)
        )
        
        refresh_token = self.jwt_service.generate_refresh_token(
            user_id=str(user.id)
        )
        
        # Step 8: Cache user session
        # TODO: Cache in Redis
        # await self.session_cache.set(user.id, {...})
        
        # Step 9: Update last_login timestamp
        user.record_login()
        await self.user_repository.save(user)
        
        # Step 10: Return tokens
        return AuthenticateUserResult(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=1800  # 30 minutes
        )

