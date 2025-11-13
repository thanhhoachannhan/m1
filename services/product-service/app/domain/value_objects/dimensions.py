"""
Dimensions Value Object
Represents product physical dimensions.
"""
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Dimensions:
    """
    Dimensions value object for product physical size.
    
    Business Rules:
    - All dimensions must be > 0
    - Unit defaults to cm (centimeters)
    - Immutable
    
    Example:
        dims = Dimensions(
            length=Decimal("30.5"),
            width=Decimal("20.0"),
            height=Decimal("5.0")
        )
        
        volume = dims.calculate_volume()  # cm³
    """
    
    length: Decimal
    width: Decimal
    height: Decimal
    unit: str = "cm"
    
    def __post_init__(self):
        """Validate dimensions."""
        # Convert to Decimal if needed
        for field_name in ['length', 'width', 'height']:
            value = getattr(self, field_name)
            if not isinstance(value, Decimal):
                try:
                    object.__setattr__(self, field_name, Decimal(str(value)))
                except (ValueError, TypeError):
                    raise ValueError(f"Invalid {field_name}: {value}")
        
        # Business Rule: All dimensions must be positive
        if self.length <= 0:
            raise ValueError("Chiều dài phải lớn hơn 0")
        if self.width <= 0:
            raise ValueError("Chiều rộng phải lớn hơn 0")
        if self.height <= 0:
            raise ValueError("Chiều cao phải lớn hơn 0")
        
        # Round to 2 decimal places
        object.__setattr__(self, 'length', self.length.quantize(Decimal("0.01")))
        object.__setattr__(self, 'width', self.width.quantize(Decimal("0.01")))
        object.__setattr__(self, 'height', self.height.quantize(Decimal("0.01")))
    
    def calculate_volume(self) -> Decimal:
        """
        Calculate volume in cubic cm.
        
        Returns:
            Decimal: Volume (length × width × height)
        """
        return self.length * self.width * self.height
    
    def to_dict(self) -> dict:
        """
        Convert to dictionary for JSON serialization.
        
        Returns:
            dict: Dimensions as dict
        """
        return {
            "length": float(self.length),
            "width": float(self.width),
            "height": float(self.height),
            "unit": self.unit
        }
    
    def __str__(self) -> str:
        """Return formatted string."""
        return f"{self.length} × {self.width} × {self.height} {self.unit}"
    
    def __repr__(self) -> str:
        """Return representation."""
        return f"Dimensions(L={self.length}, W={self.width}, H={self.height})"

