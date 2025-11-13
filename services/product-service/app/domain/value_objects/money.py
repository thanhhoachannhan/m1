"""
Money Value Object
Immutable value object for monetary amounts.
"""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation


@dataclass(frozen=True)
class Money:
    """
    Money value object with amount and currency.
    
    Business Rules:
    - Amount must be >= 0
    - Uses Decimal for precision (no float!)
    - Immutable
    - Currency defaults to VND
    
    Example:
        price = Money(Decimal("100000"))  # 100,000 VND
        price = Money.from_string("100000.50")
        
        # Arithmetic
        total = price.add(Money(Decimal("50000")))
        discounted = price.multiply(Decimal("0.9"))
    """
    
    amount: Decimal
    currency: str = "VND"
    
    def __post_init__(self):
        """Validate money amount."""
        # Ensure amount is Decimal
        if not isinstance(self.amount, Decimal):
            try:
                object.__setattr__(self, 'amount', Decimal(str(self.amount)))
            except (InvalidOperation, ValueError):
                raise ValueError(f"Invalid amount: {self.amount}")
        
        # Business Rule: Amount must be non-negative
        if self.amount < 0:
            raise ValueError("Số tiền không được âm")
        
        # Round to 2 decimal places
        object.__setattr__(self, 'amount', self.amount.quantize(Decimal("0.01")))
    
    @classmethod
    def from_string(cls, amount_str: str, currency: str = "VND") -> "Money":
        """
        Create Money from string amount.
        
        Args:
            amount_str: Amount as string (e.g., "100000.50")
            currency: Currency code
            
        Returns:
            Money: Money value object
        """
        try:
            amount = Decimal(amount_str)
            return cls(amount=amount, currency=currency)
        except (InvalidOperation, ValueError) as e:
            raise ValueError(f"Invalid amount string: {amount_str}")
    
    @classmethod
    def zero(cls, currency: str = "VND") -> "Money":
        """Create Money with zero amount."""
        return cls(amount=Decimal("0"), currency=currency)
    
    def add(self, other: "Money") -> "Money":
        """
        Add two Money amounts.
        
        Args:
            other: Money to add
            
        Returns:
            Money: Sum
            
        Raises:
            ValueError: If currencies don't match
        """
        if self.currency != other.currency:
            raise ValueError(
                f"Không thể cộng {self.currency} với {other.currency}"
            )
        return Money(amount=self.amount + other.amount, currency=self.currency)
    
    def subtract(self, other: "Money") -> "Money":
        """Subtract two Money amounts."""
        if self.currency != other.currency:
            raise ValueError(
                f"Không thể trừ {self.currency} với {other.currency}"
            )
        result_amount = self.amount - other.amount
        if result_amount < 0:
            raise ValueError("Kết quả không được âm")
        return Money(amount=result_amount, currency=self.currency)
    
    def multiply(self, factor: Decimal | int | float) -> "Money":
        """
        Multiply Money by a factor.
        
        Args:
            factor: Multiplication factor
            
        Returns:
            Money: Result
        """
        if not isinstance(factor, Decimal):
            factor = Decimal(str(factor))
        return Money(amount=self.amount * factor, currency=self.currency)
    
    def is_greater_than(self, other: "Money") -> bool:
        """Check if this Money is greater than other."""
        if self.currency != other.currency:
            raise ValueError("Cannot compare different currencies")
        return self.amount > other.amount
    
    def is_zero(self) -> bool:
        """Check if amount is zero."""
        return self.amount == Decimal("0")
    
    def __str__(self) -> str:
        """Return formatted string."""
        return f"{self.amount:,.2f} {self.currency}"
    
    def __repr__(self) -> str:
        """Return representation."""
        return f"Money({self.amount}, '{self.currency}')"

