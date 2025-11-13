"""Unit tests for Money Value Object"""
import pytest
from decimal import Decimal
from app.domain.value_objects.money import Money


class TestMoneyValueObject:
    """Test cases for Money value object."""
    
    def test_create_money_with_decimal(self):
        """Test creating money with Decimal amount."""
        money = Money(amount=Decimal("100000"))
        assert money.amount == Decimal("100000.00")
        assert money.currency == "VND"
    
    def test_create_money_from_string(self):
        """Test creating money from string amount."""
        money = Money.from_string("150000.50")
        assert money.amount == Decimal("150000.50")
    
    def test_create_zero_money(self):
        """Test creating zero money."""
        money = Money.zero()
        assert money.amount == Decimal("0.00")
        assert money.is_zero()
    
    def test_negative_amount_raises_error(self):
        """Test negative amount raises ValueError."""
        with pytest.raises(ValueError, match="Số tiền không được âm"):
            Money(amount=Decimal("-100"))
    
    def test_add_money_same_currency(self):
        """Test adding two Money objects with same currency."""
        money1 = Money(Decimal("100000"))
        money2 = Money(Decimal("50000"))
        result = money1.add(money2)
        assert result.amount == Decimal("150000.00")
    
    def test_add_money_different_currency_raises_error(self):
        """Test adding Money with different currencies raises error."""
        vnd = Money(Decimal("100000"), "VND")
        usd = Money(Decimal("100"), "USD")
        with pytest.raises(ValueError, match="Không thể cộng"):
            vnd.add(usd)
    
    def test_subtract_money(self):
        """Test subtracting money."""
        money1 = Money(Decimal("100000"))
        money2 = Money(Decimal("30000"))
        result = money1.subtract(money2)
        assert result.amount == Decimal("70000.00")
    
    def test_subtract_more_than_available_raises_error(self):
        """Test subtracting more than available raises error."""
        money1 = Money(Decimal("100000"))
        money2 = Money(Decimal("150000"))
        with pytest.raises(ValueError, match="Kết quả không được âm"):
            money1.subtract(money2)
    
    def test_multiply_by_decimal(self):
        """Test multiplying money by decimal factor."""
        money = Money(Decimal("100000"))
        result = money.multiply(Decimal("0.9"))  # 10% discount
        assert result.amount == Decimal("90000.00")
    
    def test_multiply_by_int(self):
        """Test multiplying money by integer."""
        money = Money(Decimal("50000"))
        result = money.multiply(3)
        assert result.amount == Decimal("150000.00")
    
    def test_is_greater_than(self):
        """Test comparing money amounts."""
        money1 = Money(Decimal("100000"))
        money2 = Money(Decimal("50000"))
        assert money1.is_greater_than(money2)
        assert not money2.is_greater_than(money1)
    
    def test_is_zero(self):
        """Test checking if money is zero."""
        zero_money = Money.zero()
        non_zero = Money(Decimal("100"))
        assert zero_money.is_zero()
        assert not non_zero.is_zero()
    
    def test_money_is_immutable(self):
        """Test money cannot be changed after creation."""
        money = Money(Decimal("100000"))
        with pytest.raises(Exception):  # FrozenInstanceError
            money.amount = Decimal("200000")
    
    def test_money_string_representation(self):
        """Test money string formatting."""
        money = Money(Decimal("1234567.89"))
        assert "1,234,567.89" in str(money)
        assert "VND" in str(money)
    
    def test_money_rounds_to_two_decimals(self):
        """Test money amount rounds to 2 decimal places."""
        money = Money(Decimal("100.999"))
        assert money.amount == Decimal("101.00")
    
    def test_invalid_amount_string_raises_error(self):
        """Test invalid amount string raises ValueError."""
        with pytest.raises(ValueError, match="Invalid amount string"):
            Money.from_string("invalid")

