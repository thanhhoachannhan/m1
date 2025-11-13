"""
Integration tests for UserRepositoryImpl
Tests with real database connection.
"""
import pytest
from uuid import uuid4

from app.domain.entities.user import User
from app.infrastructure.persistence.repositories.user_repository_impl import UserRepositoryImpl


class TestUserRepositoryIntegration:
    """Integration tests for UserRepository with real database."""
    
    @pytest.mark.asyncio
    async def test_save_and_find_by_id(self, test_db_session, valid_user_data):
        """Test saving user and retrieving by ID."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        
        # Act
        saved_user = await repository.save(user)
        found_user = await repository.find_by_id(saved_user.id)
        
        # Assert
        assert found_user is not None
        assert found_user.id == saved_user.id
        assert str(found_user.email) == valid_user_data["email"]
        assert found_user.username == valid_user_data["username"]
        assert found_user.first_name == valid_user_data["first_name"]
        assert found_user.last_name == valid_user_data["last_name"]
        assert str(found_user.role) == valid_user_data["role"]
        assert found_user.is_active is True
        assert found_user.is_verified is False
    
    @pytest.mark.asyncio
    async def test_find_by_email(self, test_db_session, valid_user_data):
        """Test finding user by email."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        await repository.save(user)
        
        # Act
        found_user = await repository.find_by_email(valid_user_data["email"])
        
        # Assert
        assert found_user is not None
        assert str(found_user.email) == valid_user_data["email"]
    
    @pytest.mark.asyncio
    async def test_find_by_email_case_insensitive(self, test_db_session, valid_user_data):
        """Test finding user by email is case-insensitive."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        await repository.save(user)
        
        # Act
        found_user = await repository.find_by_email("TEST@EXAMPLE.COM")
        
        # Assert
        assert found_user is not None
        assert str(found_user.email) == valid_user_data["email"]
    
    @pytest.mark.asyncio
    async def test_find_by_username(self, test_db_session, valid_user_data):
        """Test finding user by username."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        await repository.save(user)
        
        # Act
        found_user = await repository.find_by_username(valid_user_data["username"])
        
        # Assert
        assert found_user is not None
        assert found_user.username == valid_user_data["username"]
    
    @pytest.mark.asyncio
    async def test_find_by_username_case_insensitive(self, test_db_session, valid_user_data):
        """Test finding user by username is case-insensitive."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        await repository.save(user)
        
        # Act
        found_user = await repository.find_by_username("TESTUSER")
        
        # Assert
        assert found_user is not None
        assert found_user.username == valid_user_data["username"]
    
    @pytest.mark.asyncio
    async def test_exists_by_email_true(self, test_db_session, valid_user_data):
        """Test exists_by_email returns True when user exists."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        await repository.save(user)
        
        # Act
        exists = await repository.exists_by_email(valid_user_data["email"])
        
        # Assert
        assert exists is True
    
    @pytest.mark.asyncio
    async def test_exists_by_email_false(self, test_db_session):
        """Test exists_by_email returns False when user doesn't exist."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        
        # Act
        exists = await repository.exists_by_email("nonexistent@example.com")
        
        # Assert
        assert exists is False
    
    @pytest.mark.asyncio
    async def test_exists_by_username_true(self, test_db_session, valid_user_data):
        """Test exists_by_username returns True when user exists."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        await repository.save(user)
        
        # Act
        exists = await repository.exists_by_username(valid_user_data["username"])
        
        # Assert
        assert exists is True
    
    @pytest.mark.asyncio
    async def test_exists_by_username_false(self, test_db_session):
        """Test exists_by_username returns False when user doesn't exist."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        
        # Act
        exists = await repository.exists_by_username("nonexistentuser")
        
        # Assert
        assert exists is False
    
    @pytest.mark.asyncio
    async def test_update_user(self, test_db_session, valid_user_data):
        """Test updating existing user."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        saved_user = await repository.save(user)
        
        # Act
        saved_user.update_profile(first_name="Jane", last_name="Smith")
        updated_user = await repository.save(saved_user)
        
        # Assert
        assert updated_user.first_name == "Jane"
        assert updated_user.last_name == "Smith"
        
        # Verify in database
        found_user = await repository.find_by_id(updated_user.id)
        assert found_user.first_name == "Jane"
        assert found_user.last_name == "Smith"
    
    @pytest.mark.asyncio
    async def test_delete_user(self, test_db_session, valid_user_data):
        """Test deleting user."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        saved_user = await repository.save(user)
        
        # Act
        await repository.delete(saved_user.id)
        
        # Assert
        found_user = await repository.find_by_id(saved_user.id)
        assert found_user is None
    
    @pytest.mark.asyncio
    async def test_find_by_role(self, test_db_session):
        """Test finding users by role."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        
        # Create customers
        customer1 = User.create(
            email="customer1@example.com",
            username="customer1",
            password="SecurePass123",
            first_name="Customer",
            last_name="One",
            role="customer"
        )
        customer2 = User.create(
            email="customer2@example.com",
            username="customer2",
            password="SecurePass123",
            first_name="Customer",
            last_name="Two",
            role="customer"
        )
        
        # Create vendor
        vendor = User.create(
            email="vendor@example.com",
            username="vendor1",
            password="SecurePass123",
            first_name="Vendor",
            last_name="One",
            role="vendor"
        )
        
        await repository.save(customer1)
        await repository.save(customer2)
        await repository.save(vendor)
        
        # Act
        customers = await repository.find_by_role("customer")
        vendors = await repository.find_by_role("vendor")
        
        # Assert
        assert len(customers) >= 2
        assert len(vendors) >= 1
        assert all(str(u.role) == "customer" for u in customers)
        assert all(str(u.role) == "vendor" for u in vendors)
    
    @pytest.mark.asyncio
    async def test_password_hashing_persisted_correctly(self, test_db_session, valid_user_data):
        """Test password is hashed and can be verified after persistence."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        user = User.create(**valid_user_data)
        
        # Act
        saved_user = await repository.save(user)
        found_user = await repository.find_by_id(saved_user.id)
        
        # Assert
        assert found_user is not None
        assert found_user.password.verify(valid_user_data["password"])
        assert not found_user.password.verify("WrongPassword")
    
    @pytest.mark.asyncio
    async def test_entity_to_model_to_entity_mapping(self, test_db_session, valid_user_data):
        """Test Entity -> Model -> Entity mapping preserves all data."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        original_user = User.create(**valid_user_data)
        original_user.verify_email()  # Change state
        original_user.record_login()   # Set last_login
        
        # Act
        saved_user = await repository.save(original_user)
        retrieved_user = await repository.find_by_id(saved_user.id)
        
        # Assert - All fields preserved
        assert retrieved_user.id == original_user.id
        assert str(retrieved_user.email) == str(original_user.email)
        assert retrieved_user.username == original_user.username
        assert retrieved_user.first_name == original_user.first_name
        assert retrieved_user.last_name == original_user.last_name
        assert str(retrieved_user.role) == str(original_user.role)
        assert retrieved_user.is_active == original_user.is_active
        assert retrieved_user.is_verified is True  # Changed to True
        assert retrieved_user.last_login is not None  # Set
    
    @pytest.mark.asyncio
    async def test_find_nonexistent_user_returns_none(self, test_db_session):
        """Test finding non-existent user returns None."""
        # Arrange
        repository = UserRepositoryImpl(test_db_session)
        nonexistent_id = uuid4()
        
        # Act
        user = await repository.find_by_id(nonexistent_id)
        
        # Assert
        assert user is None

