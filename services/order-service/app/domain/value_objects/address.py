"""Address Value Object"""
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Address:
    """
    Value Object for shipping/billing address.
    Immutable once created.
    """
    full_name: str
    phone: str
    address_line1: str
    city: str
    district: str
    ward: str
    address_line2: Optional[str] = None
    postal_code: Optional[str] = None
    
    def __post_init__(self):
        self._validate()
    
    def _validate(self):
        if not self.full_name or len(self.full_name.strip()) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        
        if not self.phone or len(self.phone.strip()) < 10:
            raise ValueError("Phone number must be at least 10 digits.")
        
        if not self.address_line1 or len(self.address_line1.strip()) < 5:
            raise ValueError("Address line 1 must be at least 5 characters.")
        
        if not self.city:
            raise ValueError("City is required.")
        
        if not self.district:
            raise ValueError("District is required.")
        
        if not self.ward:
            raise ValueError("Ward is required.")
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "full_name": self.full_name,
            "phone": self.phone,
            "address_line1": self.address_line1,
            "address_line2": self.address_line2,
            "city": self.city,
            "district": self.district,
            "ward": self.ward,
            "postal_code": self.postal_code
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Address':
        """Create Address from dictionary."""
        return cls(
            full_name=data["full_name"],
            phone=data["phone"],
            address_line1=data["address_line1"],
            city=data["city"],
            district=data["district"],
            ward=data["ward"],
            address_line2=data.get("address_line2"),
            postal_code=data.get("postal_code")
        )
    
    def __str__(self) -> str:
        parts = [self.address_line1]
        if self.address_line2:
            parts.append(self.address_line2)
        parts.extend([self.ward, self.district, self.city])
        return ", ".join(parts)

