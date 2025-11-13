"""Money Value Object - Reused from Product Service"""
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


@dataclass(frozen=True)
class Money:
    """
    Value Object for handling monetary amounts.
    Ensures precision with Decimal and provides arithmetic operations.
    """
    amount: Decimal = field(metadata={"json_schema_extra": {"example": "100000.00"}})
    currency: str = "VND"
    
    def __post_init__(self):
        if not isinstance(self.amount, Decimal):
            try:
                object.__setattr__(self, 'amount', Decimal(str(self.amount)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
            except InvalidOperation as e:
                raise ValueError(f"Invalid amount for Money: {self.amount}") from e
        else:
            object.__setattr__(self, 'amount', self.amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
        
        if self.amount < 0:
            raise ValueError("Amount cannot be negative.")
        if not isinstance(self.currency, str) or not self.currency:
            raise ValueError("Currency must be a non-empty string.")
    
    def add(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("Cannot add Money with different currencies.")
        return Money(self.amount + other.amount, self.currency)
    
    def subtract(self, other: 'Money') -> 'Money':
        if self.currency != other.currency:
            raise ValueError("Cannot subtract Money with different currencies.")
        if self.amount < other.amount:
            raise ValueError("Cannot subtract more than available amount.")
        return Money(self.amount - other.amount, self.currency)
    
    def multiply(self, factor: Decimal | int | float) -> 'Money':
        if isinstance(factor, float):
            factor = Decimal(str(factor))
        return Money(self.amount * factor, self.currency)
    
    def is_greater_than(self, other: 'Money') -> bool:
        if self.currency != other.currency:
            raise ValueError("Cannot compare Money with different currencies.")
        return self.amount > other.amount
    
    def is_zero(self) -> bool:
        return self.amount == Decimal('0.00')
    
    def __str__(self) -> str:
        return f"{self.amount:.2f} {self.currency}"
    
    def __repr__(self) -> str:
        return f"Money(amount={self.amount!r}, currency='{self.currency}')"

