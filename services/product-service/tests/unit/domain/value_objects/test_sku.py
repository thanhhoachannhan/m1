"""Unit tests for SKU Value Object"""
import pytest
from app.domain.value_objects.sku import SKU


class TestSKUValueObject:
    """Test cases for SKU value object."""
    
    def test_create_valid_sku(self):
        """Test creating SKU with valid format."""
        sku = SKU("PROD-001-BLK")
        assert sku.value == "PROD-001-BLK"
    
    def test_sku_normalized_to_uppercase(self):
        """Test SKU is converted to uppercase."""
        sku = SKU("prod-001-blk")
        assert sku.value == "PROD-001-BLK"
    
    def test_sku_whitespace_trimmed(self):
        """Test whitespace is trimmed."""
        sku = SKU("  PROD-001  ")
        assert sku.value == "PROD-001"
    
    def test_sku_with_underscores(self):
        """Test SKU with underscores is valid."""
        sku = SKU("PROD_001_XL")
        assert sku.value == "PROD_001_XL"
    
    def test_sku_too_short_raises_error(self):
        """Test SKU shorter than 3 chars raises error."""
        with pytest.raises(ValueError, match="SKU không hợp lệ"):
            SKU("AB")
    
    def test_sku_too_long_raises_error(self):
        """Test SKU longer than 100 chars raises error."""
        long_sku = "A" * 101
        with pytest.raises(ValueError, match="SKU không hợp lệ"):
            SKU(long_sku)
    
    def test_sku_with_special_characters_raises_error(self):
        """Test SKU with invalid characters raises error."""
        with pytest.raises(ValueError, match="SKU không hợp lệ"):
            SKU("PROD@001#BLK")
    
    def test_sku_from_string(self):
        """Test creating SKU from string."""
        sku = SKU.from_string("prod-001")
        assert sku.value == "PROD-001"
    
    def test_sku_is_immutable(self):
        """Test SKU is immutable."""
        sku = SKU("PROD-001")
        with pytest.raises(Exception):
            sku.value = "PROD-002"
    
    def test_sku_string_representation(self):
        """Test SKU string conversion."""
        sku = SKU("PROD-001")
        assert str(sku) == "PROD-001"
    
    def test_sku_repr(self):
        """Test SKU repr."""
        sku = SKU("PROD-001")
        assert "SKU" in repr(sku)
        assert "PROD-001" in repr(sku)

