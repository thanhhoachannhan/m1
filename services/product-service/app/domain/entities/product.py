"""
Product Entity (Aggregate Root)
Rich domain model for products with business logic.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from uuid import UUID, uuid4
from decimal import Decimal

from ..value_objects.money import Money
from ..value_objects.sku import SKU
from ..value_objects.inventory import Inventory
from ..value_objects.dimensions import Dimensions


@dataclass
class ProductImage:
    """
    Product Image entity (child of Product aggregate).
    
    Cannot exist without a Product.
    """
    url: str
    position: int = 0
    alt_text: Optional[str] = None
    id: UUID = field(default_factory=uuid4)
    
    def __repr__(self) -> str:
        return f"ProductImage(position={self.position}, url='{self.url[:30]}...')"


@dataclass
class Product:
    """
    Product entity (Aggregate Root).
    
    Business Rules:
    - SKU must be unique (validated at repository)
    - Price must be > 0
    - compare_price must be >= price
    - Quantity must be >= 0
    - Max 10 images
    - Vendor must be verified to create products
    - Slug generated from name
    
    Example:
        product = Product.create(
            vendor_id=vendor_uuid,
            category_id=category_uuid,
            name="Áo thun cotton",
            price=Money(Decimal("150000")),
            sku="SHIRT-001",
            quantity=100
        )
        
        product.add_image("http://minio/image1.jpg")
        product.update_inventory(Inventory(50))
    """
    
    # Required fields
    vendor_id: UUID
    category_id: UUID
    name: str
    slug: str
    price: Money
    sku: SKU
    inventory: Inventory
    
    # Identity
    id: UUID = field(default_factory=uuid4)
    
    # Optional pricing
    compare_price: Optional[Money] = None
    cost_per_item: Optional[Money] = None
    discount_percent: Decimal = field(default=Decimal("0"))
    
    # Product details
    description: Optional[str] = None
    barcode: Optional[str] = None
    
    # Physical attributes
    weight: Optional[Decimal] = None
    dimensions: Optional[Dimensions] = None
    
    # Images (aggregate children)
    images: List[ProductImage] = field(default_factory=list)
    
    # Settings
    track_quantity: bool = True
    is_active: bool = True
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    
    # Domain Events
    _events: List = field(default_factory=list, repr=False, compare=False)
    
    @classmethod
    def create(
        cls,
        vendor_id: UUID,
        category_id: UUID,
        name: str,
        price: Money,
        sku: str | SKU,
        quantity: int,
        description: Optional[str] = None,
        compare_price: Optional[Money] = None,
        weight: Optional[Decimal] = None,
        dimensions: Optional[Dimensions] = None,
        barcode: Optional[str] = None
    ) -> "Product":
        """
        Factory method to create a new product.
        
        Business Logic:
        - Validates price relationships
        - Generates slug from name
        - Calculates discount if compare_price provided
        - Creates inventory
        - Emits ProductCreatedEvent
        
        Args:
            vendor_id: Vendor who owns this product
            category_id: Product category
            name: Product name
            price: Selling price
            sku: Stock Keeping Unit
            quantity: Initial stock quantity
            description: Product description
            compare_price: Original price (for discount display)
            weight: Product weight in kg
            dimensions: Product dimensions
            barcode: Product barcode
            
        Returns:
            Product: New product entity
            
        Raises:
            ValueError: If validation fails
        """
        # Convert SKU if string
        if isinstance(sku, str):
            sku = SKU(sku)
        
        # Create inventory
        inventory = Inventory(quantity=quantity)
        
        # Validate price relationship
        if compare_price and compare_price.amount < price.amount:
            raise ValueError(
                "Giá gốc phải lớn hơn hoặc bằng giá bán"
            )
        
        # Generate slug
        slug = cls._generate_slug(name)
        
        # Calculate discount
        discount_percent = Decimal("0")
        if compare_price and compare_price.amount > price.amount:
            discount_percent = (
                (compare_price.amount - price.amount) / compare_price.amount * 100
            ).quantize(Decimal("0.01"))
        
        # Create product
        product = cls(
            vendor_id=vendor_id,
            category_id=category_id,
            name=name,
            slug=slug,
            price=price,
            sku=sku,
            inventory=inventory,
            description=description,
            compare_price=compare_price,
            discount_percent=discount_percent,
            weight=weight,
            dimensions=dimensions,
            barcode=barcode,
            is_active=True,
            track_quantity=True
        )
        
        # Emit event
        from ..events.product_events import ProductCreatedEvent
        product._add_event(ProductCreatedEvent(
            product_id=product.id,
            vendor_id=product.vendor_id,
            name=product.name,
            price=float(product.price.amount),
            sku=str(product.sku)
        ))
        
        return product
    
    def update_price(
        self,
        price: Money,
        compare_price: Optional[Money] = None
    ) -> None:
        """
        Update product pricing.
        
        Args:
            price: New selling price
            compare_price: New compare price (optional)
            
        Raises:
            ValueError: If price relationship invalid
        """
        if compare_price and compare_price.amount < price.amount:
            raise ValueError("Giá gốc phải lớn hơn hoặc bằng giá bán")
        
        self.price = price
        self.compare_price = compare_price
        
        # Recalculate discount
        if compare_price and compare_price.amount > price.amount:
            self.discount_percent = (
                (compare_price.amount - price.amount) / compare_price.amount * 100
            ).quantize(Decimal("0.01"))
        else:
            self.discount_percent = Decimal("0")
        
        self.updated_at = datetime.utcnow()
    
    def update_inventory(self, new_inventory: Inventory) -> None:
        """
        Update product inventory.
        
        Args:
            new_inventory: New inventory quantity
        """
        old_quantity = self.inventory.quantity
        self.inventory = new_inventory
        self.updated_at = datetime.utcnow()
        
        # Emit events based on stock level
        if new_inventory.is_out_of_stock():
            from ..events.product_events import ProductOutOfStockEvent
            self._add_event(ProductOutOfStockEvent(
                product_id=self.id,
                product_name=self.name,
                vendor_id=self.vendor_id
            ))
        elif new_inventory.is_low_stock():
            from ..events.product_events import ProductLowStockEvent
            self._add_event(ProductLowStockEvent(
                product_id=self.id,
                product_name=self.name,
                vendor_id=self.vendor_id,
                quantity=new_inventory.quantity
            ))
    
    def add_image(self, url: str, alt_text: Optional[str] = None) -> None:
        """
        Add image to product.
        
        Business Rule: Max 10 images per product
        
        Args:
            url: Image URL
            alt_text: Alt text for image
            
        Raises:
            ValueError: If max images exceeded
        """
        if len(self.images) >= 10:
            raise ValueError("Tối đa 10 ảnh cho 1 sản phẩm")
        
        position = len(self.images)  # 0-based position
        image = ProductImage(
            url=url,
            position=position,
            alt_text=alt_text or self.name
        )
        self.images.append(image)
        self.updated_at = datetime.utcnow()
    
    def remove_image(self, image_id: UUID) -> None:
        """Remove image from product."""
        self.images = [img for img in self.images if img.id != image_id]
        # Reorder positions
        for idx, img in enumerate(self.images):
            img.position = idx
        self.updated_at = datetime.utcnow()
    
    def set_primary_image(self, image_id: UUID) -> None:
        """Set primary image (position 0)."""
        # Find image
        image = next((img for img in self.images if img.id == image_id), None)
        if not image:
            raise ValueError("Image không tồn tại")
        
        # Remove from current position
        self.images.remove(image)
        # Insert at position 0
        self.images.insert(0, image)
        # Reorder positions
        for idx, img in enumerate(self.images):
            img.position = idx
    
    def activate(self) -> None:
        """Activate product for sale."""
        self.is_active = True
        self.updated_at = datetime.utcnow()
    
    def deactivate(self) -> None:
        """Deactivate product (hide from listing)."""
        self.is_active = False
        self.updated_at = datetime.utcnow()
    
    def has_discount(self) -> bool:
        """Check if product has discount."""
        return self.discount_percent > 0
    
    @property
    def primary_image(self) -> Optional[str]:
        """Get primary image URL."""
        return self.images[0].url if self.images else None
    
    @staticmethod
    def _generate_slug(name: str) -> str:
        """
        Generate URL-friendly slug from product name.
        
        Removes Vietnamese diacritics and special characters.
        
        Args:
            name: Product name
            
        Returns:
            str: URL-friendly slug
        """
        import re
        import unicodedata
        
        # Normalize Vietnamese characters
        slug = unicodedata.normalize('NFKD', name)
        slug = slug.encode('ascii', 'ignore').decode('ascii')
        
        # Lowercase and clean
        slug = slug.lower().strip()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[\s_]+', '-', slug)
        slug = re.sub(r'^-+|-+$', '', slug)
        
        return slug
    
    def _add_event(self, event) -> None:
        """Add domain event."""
        self._events.append(event)
    
    def clear_events(self) -> List:
        """Get and clear domain events."""
        events = self._events.copy()
        self._events.clear()
        return events
    
    def __repr__(self) -> str:
        """String representation."""
        return f"Product(id={self.id}, name='{self.name}', sku='{self.sku}')"

