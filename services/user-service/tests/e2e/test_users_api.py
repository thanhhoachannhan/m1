"""
E2E tests for Users API
Tests with real HTTP requests and authentication.
"""
import pytest
from httpx import AsyncClient


class TestUsersAPI:
    """E2E tests for user endpoints."""
    
    async def _register_and_login(self, client: AsyncClient) -> str:
        """Helper: Register user and return access token."""
        # Register
        register_payload = {
            "email": "testuser@example.com",
            "username": "testuser",
            "password": "SecurePass123",
            "first_name": "John",
            "last_name": "Doe"
        }
        await client.post("/api/v1/auth/register", json=register_payload)
        
        # Login
        login_payload = {
            "username": "testuser",
            "password": "SecurePass123"
        }
        response = await client.post("/api/v1/auth/login", json=login_payload)
        return response.json()["access_token"]
    
    @pytest.mark.asyncio
    async def test_get_current_user_without_token_returns_403(
        self, test_client: AsyncClient
    ):
        """Test GET /users/me without token returns 403 Forbidden."""
        # Act
        response = await test_client.get("/api/v1/users/me")
        
        # Assert
        assert response.status_code == 403  # HTTPBearer returns 403 when no auth
    
    @pytest.mark.asyncio
    async def test_get_current_user_with_token_returns_profile(
        self, test_client: AsyncClient
    ):
        """Test GET /users/me with valid token returns user profile."""
        # Arrange - Get token
        access_token = await self._register_and_login(test_client)
        headers = {"Authorization": f"Bearer {access_token}"}
        
        # Act
        response = await test_client.get("/api/v1/users/me", headers=headers)
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == "testuser@example.com"
        assert data["username"] == "testuser"
        assert data["first_name"] == "John"
        assert data["last_name"] == "Doe"
        assert data["full_name"] == "John Doe"
        assert data["role"] == "customer"
        assert "id" in data
        assert "created_at" in data
    
    @pytest.mark.asyncio
    async def test_update_profile_success(self, test_client: AsyncClient):
        """Test PUT /users/me updates profile successfully."""
        # Arrange - Get token
        access_token = await self._register_and_login(test_client)
        headers = {"Authorization": f"Bearer {access_token}"}
        
        # Act
        update_payload = {
            "first_name": "Jane",
            "last_name": "Smith",
            "phone": "+84901234567"
        }
        response = await test_client.put(
            "/api/v1/users/me",
            json=update_payload,
            headers=headers
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "Jane"
        assert data["last_name"] == "Smith"
        assert data["phone"] == "+84901234567"
        assert data["full_name"] == "Jane Smith"
    
    @pytest.mark.asyncio
    async def test_update_profile_without_token_returns_403(
        self, test_client: AsyncClient
    ):
        """Test PUT /users/me without token returns 403 Forbidden."""
        # Act
        update_payload = {
            "first_name": "Jane"
        }
        response = await test_client.put("/api/v1/users/me", json=update_payload)
        
        # Assert
        assert response.status_code == 403  # HTTPBearer returns 403 when no auth
    
    @pytest.mark.asyncio
    async def test_update_profile_partial_update(self, test_client: AsyncClient):
        """Test updating only some fields."""
        # Arrange - Get token
        access_token = await self._register_and_login(test_client)
        headers = {"Authorization": f"Bearer {access_token}"}
        
        # Act - Update only first name
        update_payload = {
            "first_name": "Jane"
        }
        response = await test_client.put(
            "/api/v1/users/me",
            json=update_payload,
            headers=headers
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert data["first_name"] == "Jane"
        assert data["last_name"] == "Doe"  # Unchanged
    
    @pytest.mark.asyncio
    async def test_register_vendor_user(self, test_client: AsyncClient):
        """Test registering vendor user."""
        # Arrange
        payload = {
            "email": "vendor@example.com",
            "username": "vendoruser",
            "password": "SecurePass123",
            "first_name": "Vendor",
            "last_name": "Shop",
            "role": "vendor",
            "phone": "+84901234567"
        }
        
        # Act
        response = await test_client.post("/api/v1/auth/register", json=payload)
        
        # Assert
        assert response.status_code == 201
        data = response.json()
        assert data["role"] == "vendor"
        assert data["username"] == "vendoruser"

