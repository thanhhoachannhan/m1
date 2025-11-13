"""
Authentication API Schemas
Pydantic models for auth endpoints request/response.
"""
from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    """
    Request schema for user registration.
    
    POST /auth/register
    """
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=8)
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=20)
    role: str = Field(default="customer", pattern="^(customer|vendor|admin)$")
    
    @field_validator("username")
    @classmethod
    def username_lowercase(cls, v: str) -> str:
        """Convert username to lowercase."""
        return v.lower().strip()
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "user@example.com",
                "username": "johndoe",
                "password": "SecurePass123",
                "first_name": "John",
                "last_name": "Doe",
                "phone": "0901234567",
                "role": "customer"
            }
        }
    }


class LoginRequest(BaseModel):
    """
    Request schema for user login.
    
    POST /auth/login
    """
    username: str = Field(..., description="Username or email")
    password: str = Field(..., min_length=1)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "johndoe",
                "password": "SecurePass123"
            }
        }
    }


class AuthResponse(BaseModel):
    """
    Response schema for authentication (register).
    
    Returns user info without sensitive data.
    """
    id: str
    email: str
    username: str
    first_name: str
    last_name: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: str  # ISO format
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "user@example.com",
                "username": "johndoe",
                "first_name": "John",
                "last_name": "Doe",
                "role": "customer",
                "is_active": True,
                "is_verified": False,
                "created_at": "2024-01-01T00:00:00Z"
            }
        }
    }


class TokenResponse(BaseModel):
    """
    Response schema for login.
    
    Returns JWT tokens.
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 1800  # seconds (30 minutes)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_in": 1800
            }
        }
    }


class RefreshTokenRequest(BaseModel):
    """Request schema for token refresh."""
    refresh_token: str


class MessageResponse(BaseModel):
    """Generic message response."""
    message: str

