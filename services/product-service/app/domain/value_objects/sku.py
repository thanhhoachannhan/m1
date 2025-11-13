"""
SKU Value Object
Stock Keeping Unit - Unique product identifier.
"""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class SKU:
    """
    SKU (Stock Keeping Unit) value object.
    
    Business Rules:
    - Unique across system (checked at repository level)
    - Alphanumeric with hyphens/underscores allowed
    - 3-100 characters
    - Uppercase normalization
    - Immutable
    
    Example:
        sku = SKU("PROD-001-BLK")
        sku = SKU.from_string("prod-001-blk")  # → "PROD-001-BLK"
    """
    
    value: str
    
    # Pattern: Alphanumeric, hyphens, underscores
    SKU_PATTERN = r'^[A-Z0-9\-_]{3,100}$'
    
    def __post_init__(self):
        """Validate SKU format."""
        # Normalize to uppercase
        object.__setattr__(self, 'value', self.value.upper().strip())
        
        if not self._is_valid():
            raise ValueError(
                f"SKU không hợp lệ: '{self.value}'. "
                f"SKU phải có 3-100 ký tự chữ cái, số, dấu gạch ngang hoặc gạch dưới"
            )
    
    def _is_valid(self) -> bool:
        """Validate SKU format."""
        if not self.value:
            return False
        
        if len(self.value) < 3 or len(self.value) > 100:
            return False
        
        return bool(re.match(self.SKU_PATTERN, self.value))
    
    @classmethod
    def from_string(cls, sku_str: str) -> "SKU":
        """Create SKU from string (with normalization)."""
        return cls(value=sku_str)
    
    def __str__(self) -> str:
        """Return SKU as string."""
        return self.value
    
    def __repr__(self) -> str:
        """Return representation."""
        return f"SKU('{self.value}')"

