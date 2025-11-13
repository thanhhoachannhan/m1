"""
E2E tests for Authentication API
Tests with real HTTP requests and database.
"""
import pytest
from httpx import AsyncClient


class TestAuthAPI:
    """E2E tests for authentication endpoints."""
    
    @pytest.mark.asyncio
    async def test_register_user_success(self, test_client: AsyncClient):
        """Test POST /auth/register with valid data returns 201."""
        # Arrange
        payload = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe",
            "role": "customer"
        }
        
        # Act
        response = await test_client.post("/api/v1/auth/register", json=payload)
        
        # Assert
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["username"] == "testuser"
        assert data["first_name"] == "John"
        assert data["last_name"] == "Doe"
        assert data["role"] == "customer"
        assert data["is_active"] is True
        assert data["is_verified"] is False
        assert "id" in data
        assert "created_at" in data
    
    @pytest.mark.asyncio
    async def test_register_duplicate_email_returns_409(self, test_client: AsyncClient):
        """Test registering with duplicate email returns 409 Conflict."""
        # Arrange
        payload = {
            "email": "duplicate@example.com",
            "username": "user1",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        # First registration
        await test_client.post("/api/v1/auth/register", json=payload)
        
        # Second registration with same email, different username
        payload_2 = payload.copy()
        payload_2["username"] = "user2"
        
        # Act
        response = await test_client.post("/api/v1/auth/register", json=payload_2)
        
        # Assert
        assert response.status_code == 409
        assert "Email" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_register_duplicate_username_returns_409(self, test_client: AsyncClient):
        """Test registering with duplicate username returns 409 Conflict."""
        # Arrange
        payload = {
            "email": "user1@example.com",
            "username": "duplicateuser",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        # First registration
        await test_client.post("/api/v1/auth/register", json=payload)
        
        # Second registration with same username, different email
        payload_2 = payload.copy()
        payload_2["email"] = "user2@example.com"
        
        # Act
        response = await test_client.post("/api/v1/auth/register", json=payload_2)
        
        # Assert
        assert response.status_code == 409
        assert "Username" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_register_invalid_email_returns_422(self, test_client: AsyncClient):
        """Test registering with invalid email returns 422 Unprocessable Entity."""
        # Arrange
        payload = {
            "email": "invalid-email",
            "username": "testuser",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe"
        }
        
        # Act
        response = await test_client.post("/api/v1/auth/register", json=payload)
        
        # Assert
        assert response.status_code == 422  # Pydantic validation error
    
    @pytest.mark.asyncio
    async def test_register_weak_password_strength_check(self, test_client: AsyncClient):
        """Test registering with password missing requirements returns 400."""
        # Arrange - Password without uppercase
        payload = {
            "email": "test@example.com",
            "username": "testuser",
            "password": "password123",  # No uppercase
            "first_name": "John",
            "last_name": "Doe"
        }
        
        # Act
        response = await test_client.post("/api/v1/auth/register", json=payload)
        
        # Assert
        # Either 422 (length check) or 400 (strength check from domain)
        assert response.status_code in [400, 422]
    
    @pytest.mark.asyncio
    async def test_login_success_returns_tokens(self, test_client: AsyncClient):
        """Test POST /login with valid credentials returns tokens."""
        # Arrange - Register user first
        register_payload = {
            "email": "login@example.com",
            "username": "loginuser",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe"
        }
        await test_client.post("/api/v1/auth/register", json=register_payload)
        
        # Act - Login
        login_payload = {
            "username": "loginuser",
            "password": "SecurePass123"
        }
        response = await test_client.post("/api/v1/auth/login", json=login_payload)
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] == 1800
    
    @pytest.mark.asyncio
    async def test_login_with_email_success(self, test_client: AsyncClient):
        """Test login with email instead of username."""
        # Arrange - Register user first
        register_payload = {
            "email": "email@example.com",
            "username": "emailuser",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe"
        }
        await test_client.post("/api/v1/auth/register", json=register_payload)
        
        # Act - Login with email
        login_payload = {
            "username": "email@example.com",  # Using email as username
            "password": "SecurePass123"
        }
        response = await test_client.post("/api/v1/auth/login", json=login_payload)
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
    
    @pytest.mark.asyncio
    async def test_login_wrong_password_returns_401(self, test_client: AsyncClient):
        """Test login with wrong password returns 401 Unauthorized."""
        # Arrange - Register user first
        register_payload = {
            "email": "wrong@example.com",
            "username": "wronguser",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe"
        }
        await test_client.post("/api/v1/auth/register", json=register_payload)
        
        # Act - Login with wrong password
        login_payload = {
            "username": "wronguser",
            "password": "WrongPassword123"
        }
        response = await test_client.post("/api/v1/auth/login", json=login_payload)
        
        # Assert
        assert response.status_code == 401
        assert "Sai username hoặc mật khẩu" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_login_nonexistent_user_returns_401(self, test_client: AsyncClient):
        """Test login with non-existent user returns 401."""
        # Act
        login_payload = {
            "username": "nonexistent",
            "password": "SecurePass123"
        }
        response = await test_client.post("/api/v1/auth/login", json=login_payload)
        
        # Assert
        assert response.status_code == 401
        assert "Sai username hoặc mật khẩu" in response.json()["detail"]
    
    @pytest.mark.asyncio
    async def test_health_check(self, test_client: AsyncClient):
        """Test GET /health returns healthy status."""
        # Act
        response = await test_client.get("/health")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "service" in data

