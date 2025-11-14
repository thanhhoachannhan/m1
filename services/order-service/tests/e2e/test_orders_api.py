"""E2E tests for Order API endpoints."""
import pytest
from uuid import uuid4


class TestOrdersAPI:
    """E2E tests for /api/v1/orders endpoints."""
    
    @pytest.mark.asyncio
    async def test_health_endpoint(self, client):
        """Test /health endpoint."""
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "order-service"
    
    @pytest.mark.asyncio
    async def test_metrics_endpoint(self, client):
        """Test /metrics endpoint."""
        response = await client.get("/metrics")
        assert response.status_code == 200
        assert "order_service" in response.text or "python_" in response.text
    
    @pytest.mark.asyncio
    async def test_create_order_success(self, client):
        """Test creating an order."""
        order_data = {
            "customer_id": str(uuid4()),
            "items": [
                {
                    "product_id": str(uuid4()),
                    "vendor_id": str(uuid4()),
                    "product_name": "Test Product",
                    "product_sku": "TEST-001",
                    "quantity": 2,
                    "unit_price": "100000"
                }
            ],
            "shipping_address": {
                "full_name": "John Doe",
                "phone": "0901234567",
                "address_line1": "123 Test St",
                "city": "Hanoi",
                "district": "Ba Dinh",
                "ward": "Ward 1"
            },
            "payment_method": "cod"
        }
        
        response = await client.post("/api/v1/orders/", json=order_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["order_number"].startswith("ORD-")
        assert data["status"] == "pending"
        assert len(data["items"]) == 1
        
        # Check calculations
        # Subtotal = 100000 * 2 = 200000
        # Tax = 200000 * 0.10 = 20000
        # Shipping = 30000 (< 500k)
        # Total = 200000 + 20000 + 30000 = 250000
        assert float(data["subtotal"]) == 200000.00
        assert float(data["tax_amount"]) == 20000.00
        assert float(data["shipping_amount"]) == 30000.00
        assert float(data["total_amount"]) == 250000.00
    
    @pytest.mark.asyncio
    async def test_create_order_free_shipping(self, client):
        """Test free shipping for orders >= 500k."""
        order_data = {
            "customer_id": str(uuid4()),
            "items": [
                {
                    "product_id": str(uuid4()),
                    "vendor_id": str(uuid4()),
                    "product_name": "Expensive Product",
                    "product_sku": "EXP-001",
                    "quantity": 1,
                    "unit_price": "600000"
                }
            ],
            "shipping_address": {
                "full_name": "Jane Smith",
                "phone": "0987654321",
                "address_line1": "456 Oak Ave",
                "city": "HCM",
                "district": "District 1",
                "ward": "Ward 2"
            }
        }
        
        response = await client.post("/api/v1/orders/", json=order_data)
        assert response.status_code == 201
        
        data = response.json()
        # Subtotal >= 500k → Free shipping
        assert float(data["subtotal"]) == 600000.00
        assert float(data["shipping_amount"]) == 0.00
        # Total = 600000 + 60000 (tax) + 0 (shipping) = 660000
        assert float(data["total_amount"]) == 660000.00
    
    @pytest.mark.asyncio
    async def test_create_order_empty_items_fails(self, client):
        """Test creating order with no items fails."""
        order_data = {
            "customer_id": str(uuid4()),
            "items": [],
            "shipping_address": {
                "full_name": "John Doe",
                "phone": "0901234567",
                "address_line1": "123 Test St",
                "city": "Hanoi",
                "district": "Ba Dinh",
                "ward": "Ward 1"
            }
        }
        
        response = await client.post("/api/v1/orders/", json=order_data)
        assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_get_order_by_id(self, client):
        """Test getting order by ID."""
        # First create an order
        create_data = {
            "customer_id": str(uuid4()),
            "items": [
                {
                    "product_id": str(uuid4()),
                    "vendor_id": str(uuid4()),
                    "product_name": "Get Test Product",
                    "product_sku": "GET-001",
                    "quantity": 1,
                    "unit_price": "75000"
                }
            ],
            "shipping_address": {
                "full_name": "Test User",
                "phone": "0901234567",
                "address_line1": "789 Test Rd",
                "city": "Hanoi",
                "district": "Dong Da",
                "ward": "Ward 5"
            }
        }
        
        create_response = await client.post("/api/v1/orders/", json=create_data)
        created_order = create_response.json()
        
        # Get the order
        get_response = await client.get(f"/api/v1/orders/{created_order['order_id']}")
        assert get_response.status_code == 200
        
        data = get_response.json()
        assert data["order_id"] == created_order["order_id"]
        assert data["order_number"] == created_order["order_number"]
    
    @pytest.mark.asyncio
    async def test_get_order_not_found(self, client):
        """Test getting non-existent order."""
        fake_id = uuid4()
        response = await client.get(f"/api/v1/orders/{fake_id}")
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_create_order_multi_vendor(self, client):
        """Test creating order with multiple vendors."""
        vendor1 = uuid4()
        vendor2 = uuid4()
        
        order_data = {
            "customer_id": str(uuid4()),
            "items": [
                {
                    "product_id": str(uuid4()),
                    "vendor_id": str(vendor1),
                    "product_name": "Product from Vendor 1",
                    "product_sku": "V1-P1",
                    "quantity": 1,
                    "unit_price": "150000"
                },
                {
                    "product_id": str(uuid4()),
                    "vendor_id": str(vendor2),
                    "product_name": "Product from Vendor 2",
                    "product_sku": "V2-P1",
                    "quantity": 2,
                    "unit_price": "200000"
                }
            ],
            "shipping_address": {
                "full_name": "Multi Vendor Test",
                "phone": "0901111111",
                "address_line1": "100 Multi St",
                "city": "HCM",
                "district": "District 3",
                "ward": "Ward 7"
            }
        }
        
        response = await client.post("/api/v1/orders/", json=order_data)
        assert response.status_code == 201
        
        data = response.json()
        assert len(data["items"]) == 2
        # Subtotal = 150000 + (200000 * 2) = 550000
        assert float(data["subtotal"]) == 550000.00
        # Free shipping >= 500k
        assert float(data["shipping_amount"]) == 0.00

