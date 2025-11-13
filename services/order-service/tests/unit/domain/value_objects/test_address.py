"""Unit tests for Address Value Object"""
import pytest

from app.domain.value_objects.address import Address


class TestAddressValueObject:
    """Tests for Address Value Object."""
    
    def test_create_valid_address(self):
        """Test creating a valid address."""
        address = Address(
            full_name="John Doe",
            phone="0901234567",
            address_line1="123 Main St",
            city="Hanoi",
            district="Hoan Kiem",
            ward="Ward 1"
        )
        
        assert address.full_name == "John Doe"
        assert address.phone == "0901234567"
        assert address.city == "Hanoi"
    
    def test_create_address_with_optional_fields(self):
        """Test creating address with optional fields."""
        address = Address(
            full_name="Jane Smith",
            phone="0987654321",
            address_line1="456 Oak Ave",
            address_line2="Apartment 5B",
            city="Ho Chi Minh",
            district="District 1",
            ward="Ward 3",
            postal_code="70000"
        )
        
        assert address.address_line2 == "Apartment 5B"
        assert address.postal_code == "70000"
    
    def test_empty_full_name_raises_error(self):
        """Test that empty full name raises error."""
        with pytest.raises(ValueError, match="Full name must be at least 2 characters"):
            Address(
                full_name="",
                phone="0901234567",
                address_line1="123 Main St",
                city="Hanoi",
                district="District 1",
                ward="Ward 1"
            )
    
    def test_short_phone_raises_error(self):
        """Test that short phone number raises error."""
        with pytest.raises(ValueError, match="Phone number must be at least 10 digits"):
            Address(
                full_name="John Doe",
                phone="123",
                address_line1="123 Main St",
                city="Hanoi",
                district="District 1",
                ward="Ward 1"
            )
    
    def test_missing_city_raises_error(self):
        """Test that missing city raises error."""
        with pytest.raises(ValueError, match="City is required"):
            Address(
                full_name="John Doe",
                phone="0901234567",
                address_line1="123 Main St",
                city="",
                district="District 1",
                ward="Ward 1"
            )
    
    def test_to_dict(self):
        """Test converting address to dictionary."""
        address = Address(
            full_name="John Doe",
            phone="0901234567",
            address_line1="123 Main St",
            city="Hanoi",
            district="District 1",
            ward="Ward 1"
        )
        
        addr_dict = address.to_dict()
        assert addr_dict["full_name"] == "John Doe"
        assert addr_dict["city"] == "Hanoi"
    
    def test_from_dict(self):
        """Test creating address from dictionary."""
        data = {
            "full_name": "John Doe",
            "phone": "0901234567",
            "address_line1": "123 Main St",
            "city": "Hanoi",
            "district": "District 1",
            "ward": "Ward 1"
        }
        
        address = Address.from_dict(data)
        assert address.full_name == "John Doe"
        assert address.city == "Hanoi"
    
    def test_address_is_immutable(self):
        """Test that address is immutable."""
        address = Address(
            full_name="John Doe",
            phone="0901234567",
            address_line1="123 Main St",
            city="Hanoi",
            district="District 1",
            ward="Ward 1"
        )
        
        with pytest.raises(Exception):  # FrozenInstanceError or AttributeError
            address.full_name = "Jane Doe"
    
    def test_string_representation(self):
        """Test address string representation."""
        address = Address(
            full_name="John Doe",
            phone="0901234567",
            address_line1="123 Main St",
            address_line2="Apt 5",
            city="Hanoi",
            district="Hoan Kiem",
            ward="Ward 1"
        )
        
        addr_str = str(address)
        assert "123 Main St" in addr_str
        assert "Ward 1" in addr_str
        assert "Hanoi" in addr_str

