"""Unit tests for Dimensions Value Object"""
import pytest
from decimal import Decimal
from app.domain.value_objects.dimensions import Dimensions


class TestDimensionsValueObject:
    """Test cases for Dimensions value object."""
    
    def test_create_dimensions(self):
        """Test creating dimensions with valid values."""
        dims = Dimensions(
            length=Decimal("30.5"),
            width=Decimal("20.0"),
            height=Decimal("5.0")
        )
        assert dims.length == Decimal("30.50")
        assert dims.width == Decimal("20.00")
        assert dims.height == Decimal("5.00")
        assert dims.unit == "cm"
    
    def test_calculate_volume(self):
        """Test volume calculation."""
        dims = Dimensions(
            length=Decimal("30"),
            width=Decimal("20"),
            height=Decimal("5")
        )
        volume = dims.calculate_volume()
        assert volume == Decimal("3000")  # 30 * 20 * 5
    
    def test_to_dict(self):
        """Test converting to dictionary."""
        dims = Dimensions(
            length=Decimal("30.5"),
            width=Decimal("20.0"),
            height=Decimal("5.0")
        )
        result = dims.to_dict()
        assert result["length"] == 30.5
        assert result["width"] == 20.0
        assert result["height"] == 5.0
        assert result["unit"] == "cm"
    
    def test_zero_length_raises_error(self):
        """Test zero length raises error."""
        with pytest.raises(ValueError, match="Chiều dài phải lớn hơn 0"):
            Dimensions(
                length=Decimal("0"),
                width=Decimal("20"),
                height=Decimal("5")
            )
    
    def test_negative_width_raises_error(self):
        """Test negative width raises error."""
        with pytest.raises(ValueError, match="Chiều rộng phải lớn hơn 0"):
            Dimensions(
                length=Decimal("30"),
                width=Decimal("-20"),
                height=Decimal("5")
            )
    
    def test_dimensions_is_immutable(self):
        """Test dimensions is immutable."""
        dims = Dimensions(
            length=Decimal("30"),
            width=Decimal("20"),
            height=Decimal("5")
        )
        with pytest.raises(Exception):
            dims.length = Decimal("40")
    
    def test_string_representation(self):
        """Test dimensions string formatting."""
        dims = Dimensions(
            length=Decimal("30.5"),
            width=Decimal("20.0"),
            height=Decimal("5.0")
        )
        result = str(dims)
        assert "30.5" in result
        assert "20.0" in result
        assert "5.0" in result
        assert "cm" in result

