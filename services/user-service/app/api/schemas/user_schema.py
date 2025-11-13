"""
User API Schemas
Pydantic models for user endpoints request/response.
"""
from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    """
    Response schema for user information.
    
    Used in GET /users/me, PUT /users/me
    """
    id: str
    email: str
    username: str
    first_name: str
    last_name: str
    full_name: str
    phone: str | None
    role: str
    is_active: bool
    is_verified: bool
    created_at: str  # ISO format
    updated_at: str  # ISO format
    last_login: str | None  # ISO format
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "user@example.com",
                "username": "johndoe",
                "first_name": "John",
                "last_name": "Doe",
                "full_name": "John Doe",
                "phone": "0901234567",
                "role": "customer",
                "is_active": True,
                "is_verified": False,
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z",
                "last_login": None
            }
        }
    }


class UpdateProfileRequest(BaseModel):
    """
    Request schema for updating user profile.
    
    PUT /users/me
    """
    first_name: str | None = Field(None, min_length=1, max_length=100)
    last_name: str | None = Field(None, min_length=1, max_length=100)
    phone: str | None = Field(None, max_length=20)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "first_name": "Jane",
                "last_name": "Smith",
                "phone": "+84901234567"
            }
        }
    }

