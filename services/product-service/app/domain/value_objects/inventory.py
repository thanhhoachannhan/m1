"""
Inventory Value Object
Represents product inventory/stock quantity.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Inventory:
    """
    Inventory value object for product stock management.
    
    Business Rules:
    - Quantity must be >= 0
    - Immutable
    - Supports increment/decrement operations (returns new instance)
    
    Example:
        inventory = Inventory(quantity=100)
        inventory.is_in_stock()  # True
        inventory.is_low_stock()  # False (if <= 10)
        
        # Operations return new instances
        new_inv = inventory.increment(50)  # 150
        new_inv = inventory.decrement(30)  # 70
    """
    
    quantity: int
    
    # Low stock threshold
    LOW_STOCK_THRESHOLD = 10
    CRITICAL_STOCK_THRESHOLD = 3
    
    def __post_init__(self):
        """Validate inventory quantity."""
        if not isinstance(self.quantity, int):
            try:
                object.__setattr__(self, 'quantity', int(self.quantity))
            except (ValueError, TypeError):
                raise ValueError(f"Invalid quantity: {self.quantity}")
        
        # Business Rule: Quantity cannot be negative
        if self.quantity < 0:
            raise ValueError("Số lượng không được âm")
    
    @classmethod
    def empty(cls) -> "Inventory":
        """Create empty inventory (quantity = 0)."""
        return cls(quantity=0)
    
    def increment(self, amount: int) -> "Inventory":
        """
        Increase inventory quantity.
        
        Args:
            amount: Amount to add
            
        Returns:
            Inventory: New inventory with increased quantity
        """
        if amount < 0:
            raise ValueError("Increment amount must be >= 0")
        return Inventory(quantity=self.quantity + amount)
    
    def decrement(self, amount: int) -> "Inventory":
        """
        Decrease inventory quantity.
        
        Args:
            amount: Amount to subtract
            
        Returns:
            Inventory: New inventory with decreased quantity
            
        Raises:
            ValueError: If result would be negative
        """
        if amount < 0:
            raise ValueError("Decrement amount must be >= 0")
        
        new_quantity = self.quantity - amount
        if new_quantity < 0:
            raise ValueError(
                f"Số lượng không đủ. Hiện có {self.quantity}, cần {amount}"
            )
        
        return Inventory(quantity=new_quantity)
    
    def is_in_stock(self) -> bool:
        """Check if product is in stock."""
        return self.quantity > 0
    
    def is_out_of_stock(self) -> bool:
        """Check if product is out of stock."""
        return self.quantity == 0
    
    def is_low_stock(self) -> bool:
        """Check if stock is low (<= threshold)."""
        return 0 < self.quantity <= self.LOW_STOCK_THRESHOLD
    
    def is_critical_stock(self) -> bool:
        """Check if stock is critically low."""
        return 0 < self.quantity <= self.CRITICAL_STOCK_THRESHOLD
    
    def __str__(self) -> str:
        """Return quantity as string."""
        return str(self.quantity)
    
    def __repr__(self) -> str:
        """Return representation."""
        return f"Inventory({self.quantity})"

