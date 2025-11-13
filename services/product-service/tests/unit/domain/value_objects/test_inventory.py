"""Unit tests for Inventory Value Object"""
import pytest
from app.domain.value_objects.inventory import Inventory


class TestInventoryValueObject:
    """Test cases for Inventory value object."""
    
    def test_create_inventory(self):
        """Test creating inventory with valid quantity."""
        inv = Inventory(quantity=100)
        assert inv.quantity == 100
    
    def test_create_empty_inventory(self):
        """Test creating empty inventory."""
        inv = Inventory.empty()
        assert inv.quantity == 0
        assert inv.is_out_of_stock()
    
    def test_negative_quantity_raises_error(self):
        """Test negative quantity raises error."""
        with pytest.raises(ValueError, match="Số lượng không được âm"):
            Inventory(quantity=-10)
    
    def test_increment_inventory(self):
        """Test increasing inventory quantity."""
        inv = Inventory(100)
        new_inv = inv.increment(50)
        assert new_inv.quantity == 150
        assert inv.quantity == 100  # Original unchanged (immutable)
    
    def test_decrement_inventory(self):
        """Test decreasing inventory quantity."""
        inv = Inventory(100)
        new_inv = inv.decrement(30)
        assert new_inv.quantity == 70
    
    def test_decrement_more_than_available_raises_error(self):
        """Test decrementing more than available raises error."""
        inv = Inventory(50)
        with pytest.raises(ValueError, match="Số lượng không đủ"):
            inv.decrement(100)
    
    def test_is_in_stock(self):
        """Test checking if in stock."""
        inv = Inventory(10)
        assert inv.is_in_stock()
    
    def test_is_out_of_stock(self):
        """Test checking if out of stock."""
        inv = Inventory(0)
        assert inv.is_out_of_stock()
        assert not inv.is_in_stock()
    
    def test_is_low_stock(self):
        """Test low stock detection (<= 10)."""
        inv_low = Inventory(10)
        inv_ok = Inventory(11)
        assert inv_low.is_low_stock()
        assert not inv_ok.is_low_stock()
    
    def test_is_critical_stock(self):
        """Test critical stock detection (<= 3)."""
        inv_critical = Inventory(3)
        inv_low = Inventory(5)
        assert inv_critical.is_critical_stock()
        assert not inv_low.is_critical_stock()
    
    def test_inventory_is_immutable(self):
        """Test inventory is immutable."""
        inv = Inventory(100)
        with pytest.raises(Exception):
            inv.quantity = 200
    
    def test_string_representation(self):
        """Test inventory string conversion."""
        inv = Inventory(100)
        assert str(inv) == "100"

