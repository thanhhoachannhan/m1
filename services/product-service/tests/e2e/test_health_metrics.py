"""E2E tests for Health and Metrics endpoints."""
import pytest


class TestHealthAndMetrics:
    """E2E tests for /health and /metrics endpoints."""
    
    @pytest.mark.asyncio
    async def test_health_endpoint_returns_200(self, client):
        """Test /health endpoint returns 200 OK."""
        response = await client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "product-service"
    
    @pytest.mark.asyncio
    async def test_root_endpoint_returns_200(self, client):
        """Test root endpoint returns 200 OK."""
        response = await client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "product-service"
        assert data["version"] == "1.0.0"
        assert data["status"] == "running"
    
    @pytest.mark.asyncio
    async def test_metrics_endpoint_returns_data(self, client):
        """Test /metrics endpoint returns Prometheus metrics."""
        response = await client.get("/metrics")
        
        assert response.status_code == 200
        content = response.text
        
        # Check for Prometheus format
        assert "# HELP" in content or "# TYPE" in content or "product_service" in content
        
        # Should contain some metrics
        assert len(content) > 0
    
    @pytest.mark.asyncio
    async def test_metrics_endpoint_content_type(self, client):
        """Test /metrics endpoint has correct content type."""
        response = await client.get("/metrics")
        
        assert response.status_code == 200
        # Prometheus metrics should have specific content type
        content_type = response.headers.get("content-type", "")
        assert "text/plain" in content_type or "application/openmetrics-text" in content_type
    
    @pytest.mark.asyncio
    async def test_api_docs_accessible(self, client):
        """Test API documentation is accessible."""
        response = await client.get("/docs")
        
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_openapi_json_accessible(self, client):
        """Test OpenAPI JSON schema is accessible."""
        response = await client.get("/openapi.json")
        
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert data["info"]["title"] == "Product Service"

