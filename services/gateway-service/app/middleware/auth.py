"""Auth Middleware for JWT Validation"""
import jwt
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional, List

# JWT Configuration
JWT_SECRET_KEY = "dev-secret-key-change-in-production-min-32-characters-long"
JWT_ALGORITHM = "HS256"

security = HTTPBearer()


class AuthMiddleware:
    """
    JWT Authentication Middleware.
    Validates JWT tokens and extracts user context.
    """
    
    @staticmethod
    def decode_token(token: str) -> dict:
        """Decode and validate JWT token."""
        try:
            payload = jwt.decode(
                token,
                JWT_SECRET_KEY,
                algorithms=[JWT_ALGORITHM]
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.InvalidTokenError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )
    
    @staticmethod
    async def get_current_user(
        credentials: HTTPAuthorizationCredentials
    ) -> dict:
        """Get current user from JWT token."""
        token = credentials.credentials
        payload = AuthMiddleware.decode_token(token)
        return payload
    
    @staticmethod
    def require_role(allowed_roles: List[str]):
        """
        Dependency to require specific roles.
        
        Usage:
            @router.get("/admin", dependencies=[Depends(require_role(["admin"]))])
        """
        async def role_checker(
            credentials: HTTPAuthorizationCredentials = Depends(security)
        ):
            payload = AuthMiddleware.decode_token(credentials.credentials)
            user_role = payload.get("role")
            
            if user_role not in allowed_roles:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Role '{user_role}' not authorized. Required: {allowed_roles}"
                )
            
            return payload
        
        return role_checker


async def extract_user_from_request(request: Request) -> Optional[dict]:
    """
    Extract user from request headers.
    Returns None if no auth header or invalid token.
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    
    try:
        token = auth_header.split(" ")[1]
        payload = AuthMiddleware.decode_token(token)
        return payload
    except:
        return None

