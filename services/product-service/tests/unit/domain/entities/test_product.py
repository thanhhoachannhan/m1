"""Unit tests for Product Entity"""
import pytest
from uuid import uuid4
from decimal import Decimal
from app.domain.entities.product import Product, ProductImage
from app.domain.value_objects.money import Money
from app.domain.value_objects.sku import SKU
from app.domain.value_objects.inventory import Inventory
from app.domain.value_objects.dimensions import Dimensions


class TestProductEntity:
    """Test cases for Product entity."""
    
    def test_create_product(self):
        """Test creating product with required fields."""
        vendor_id = uuid4()
        category_id = uuid4()
        
        product = Product.create(
            vendor_id=vendor_id,
            category_id=category_id,
            name="Áo thun cotton",
            price=Money(Decimal("150000")),
            sku="SHIRT-001",
            quantity=100
        )
        
        assert product.vendor_id == vendor_id
        assert product.category_id == category_id
        assert product.name == "Áo thun cotton"
        assert product.slug == "ao-thun-cotton"
        assert product.price.amount == Decimal("150000.00")
        assert str(product.sku) == "SHIRT-001"
        assert product.inventory.quantity == 100
        assert product.is_active is True
    
    def test_create_product_with_compare_price(self):
        """Test creating product with compare price calculates discount."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Discounted Product",
            price=Money(Decimal("90000")),
            compare_price=Money(Decimal("100000")),
            sku="DISC-001",
            quantity=50
        )
        
        assert product.compare_price.amount == Decimal("100000.00")
        assert product.discount_percent == Decimal("10.00")  # 10% off
        assert product.has_discount()
    
    def test_compare_price_less_than_price_raises_error(self):
        """Test compare_price < price raises error."""
        with pytest.raises(ValueError, match="Giá gốc phải lớn hơn"):
            Product.create(
                vendor_id=uuid4(),
                category_id=uuid4(),
                name="Invalid Product",
                price=Money(Decimal("100000")),
                compare_price=Money(Decimal("50000")),  # Lower than price
                sku="INV-001",
                quantity=10
            )
    
    def test_update_price(self):
        """Test updating product price."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=50
        )
        
        product.update_price(
            price=Money(Decimal("80000")),
            compare_price=Money(Decimal("100000"))
        )
        
        assert product.price.amount == Decimal("80000.00")
        assert product.discount_percent == Decimal("20.00")
    
    def test_update_inventory(self):
        """Test updating inventory."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=100
        )
        
        product.update_inventory(Inventory(50))
        assert product.inventory.quantity == 50
    
    def test_add_image(self):
        """Test adding image to product."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=10
        )
        
        product.add_image("http://minio/image1.jpg")
        product.add_image("http://minio/image2.jpg")
        
        assert len(product.images) == 2
        assert product.images[0].position == 0
        assert product.images[1].position == 1
        assert product.primary_image == "http://minio/image1.jpg"
    
    def test_add_more_than_10_images_raises_error(self):
        """Test adding more than 10 images raises error."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=10
        )
        
        # Add 10 images
        for i in range(10):
            product.add_image(f"http://minio/image{i}.jpg")
        
        # Try to add 11th image
        with pytest.raises(ValueError, match="Tối đa 10 ảnh"):
            product.add_image("http://minio/image11.jpg")
    
    def test_remove_image(self):
        """Test removing image from product."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=10
        )
        
        product.add_image("http://minio/image1.jpg")
        product.add_image("http://minio/image2.jpg")
        
        image_id = product.images[0].id
        product.remove_image(image_id)
        
        assert len(product.images) == 1
        assert product.images[0].url == "http://minio/image2.jpg"
        assert product.images[0].position == 0  # Reordered
    
    def test_activate_deactivate_product(self):
        """Test activating and deactivating product."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=10
        )
        
        product.deactivate()
        assert product.is_active is False
        
        product.activate()
        assert product.is_active is True
    
    def test_product_emits_created_event(self):
        """Test product creation emits event."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=10
        )
        
        events = product.clear_events()
        assert len(events) == 1
        assert events[0].__class__.__name__ == "ProductCreatedEvent"
    
    def test_update_inventory_to_zero_emits_out_of_stock_event(self):
        """Test updating inventory to 0 emits out of stock event."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=10
        )
        product.clear_events()  # Clear creation event
        
        product.update_inventory(Inventory(0))
        
        events = product.clear_events()
        assert len(events) == 1
        assert events[0].__class__.__name__ == "ProductOutOfStockEvent"
    
    def test_update_inventory_to_low_emits_low_stock_event(self):
        """Test updating inventory to low level emits event."""
        product = Product.create(
            vendor_id=uuid4(),
            category_id=uuid4(),
            name="Product",
            price=Money(Decimal("100000")),
            sku="PROD-001",
            quantity=100
        )
        product.clear_events()
        
        product.update_inventory(Inventory(5))  # Low stock
        
        events = product.clear_events()
        assert len(events) == 1
        assert events[0].__class__.__name__ == "ProductLowStockEvent"

