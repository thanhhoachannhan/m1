"""Unit tests for Auth Middleware"""
import pytest
from fastapi import HTTPException

from app.middleware.auth import AuthMiddleware


class TestAuthMiddleware:
    """Tests for AuthMiddleware."""
    
    def test_decode_valid_token(self, valid_jwt_token):
        """Test decoding valid JWT token."""
        payload = AuthMiddleware.decode_token(valid_jwt_token)
        
        assert payload["email"] == "test@example.com"
        assert payload["role"] == "customer"
    
    def test_decode_expired_token_raises_exception(self, expired_jwt_token):
        """Test that expired token raises exception."""
        with pytest.raises(HTTPException) as exc_info:
            AuthMiddleware.decode_token(expired_jwt_token)
        
        assert exc_info.value.status_code == 401
        assert "expired" in str(exc_info.value.detail).lower()
    
    def test_decode_invalid_token_raises_exception(self):
        """Test that invalid token raises exception."""
        with pytest.raises(HTTPException) as exc_info:
            AuthMiddleware.decode_token("invalid.token.here")
        
        assert exc_info.value.status_code == 401
    
    def test_extract_user_role(self, valid_jwt_token):
        """Test extracting user role from token."""
        payload = AuthMiddleware.decode_token(valid_jwt_token)
        assert payload["role"] == "customer"
    
    def test_admin_token_has_admin_role(self, admin_jwt_token):
        """Test admin token has correct role."""
        payload = AuthMiddleware.decode_token(admin_jwt_token)
        assert payload["role"] == "admin"

