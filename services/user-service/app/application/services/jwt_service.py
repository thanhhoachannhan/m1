"""
JWT Service
Handles JWT token generation and validation.
"""
from datetime import datetime, timedelta
from typing import Dict, Any
import jwt


class JWTService:
    """
    Service for generating and validating JWT tokens.
    
    Business Rules:
    - Access token expires in 30 minutes
    - Refresh token expires in 7 days
    - Algorithm: HS256
    """
    
    def __init__(
        self,
        secret_key: str,
        algorithm: str = "HS256",
        access_token_expire_minutes: int = 30,
        refresh_token_expire_days: int = 7
    ):
        """
        Initialize JWT service.
        
        Args:
            secret_key: Secret key for signing tokens
            algorithm: JWT algorithm (default: HS256)
            access_token_expire_minutes: Access token expiration in minutes
            refresh_token_expire_days: Refresh token expiration in days
        """
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.access_token_expire_minutes = access_token_expire_minutes
        self.refresh_token_expire_days = refresh_token_expire_days
    
    def generate_access_token(
        self,
        user_id: str,
        username: str,
        email: str,
        role: str
    ) -> str:
        """
        Generate access token.
        
        Payload includes:
        - sub: user_id
        - username
        - email
        - role
        - type: "access"
        - exp: expiration timestamp
        
        Args:
            user_id: User UUID as string
            username: Username
            email: Email address
            role: User role
            
        Returns:
            str: JWT access token
        """
        now = datetime.utcnow()
        expires = now + timedelta(minutes=self.access_token_expire_minutes)
        
        payload = {
            "sub": user_id,
            "username": username,
            "email": email,
            "role": role,
            "type": "access",
            "iat": now,
            "exp": expires
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def generate_refresh_token(self, user_id: str) -> str:
        """
        Generate refresh token.
        
        Payload includes:
        - sub: user_id
        - type: "refresh"
        - exp: expiration timestamp
        
        Args:
            user_id: User UUID as string
            
        Returns:
            str: JWT refresh token
        """
        now = datetime.utcnow()
        expires = now + timedelta(days=self.refresh_token_expire_days)
        
        payload = {
            "sub": user_id,
            "type": "refresh",
            "iat": now,
            "exp": expires
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def decode_token(self, token: str) -> Dict[str, Any]:
        """
        Decode and validate JWT token.
        
        Args:
            token: JWT token string
            
        Returns:
            Dict: Decoded payload
            
        Raises:
            jwt.ExpiredSignatureError: If token is expired
            jwt.InvalidTokenError: If token is invalid
        """
        return jwt.decode(
            token,
            self.secret_key,
            algorithms=[self.algorithm]
        )
    
    def verify_token(self, token: str) -> bool:
        """
        Verify if token is valid.
        
        Args:
            token: JWT token string
            
        Returns:
            bool: True if valid, False otherwise
        """
        try:
            self.decode_token(token)
            return True
        except jwt.InvalidTokenError:
            return False

