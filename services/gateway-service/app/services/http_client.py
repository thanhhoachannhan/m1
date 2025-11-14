"""HTTP Client with Retry and Circuit Breaker"""
import httpx
import logging
from typing import Optional, Dict, Any
from .circuit_breaker import (
    CircuitBreaker,
    user_service_breaker,
    product_service_breaker,
    order_service_breaker
)

logger = logging.getLogger(__name__)


class ServiceClient:
    """
    HTTP Client for backend services.
    Includes retry logic and circuit breaker.
    """
    
    def __init__(
        self,
        base_url: str,
        circuit_breaker: CircuitBreaker,
        timeout: int = 10
    ):
        self.base_url = base_url
        self.circuit_breaker = circuit_breaker
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
    
    async def get(
        self,
        path: str,
        headers: Optional[Dict] = None,
        params: Optional[Dict] = None
    ) -> httpx.Response:
        """GET request with circuit breaker."""
        url = f"{self.base_url}{path}"
        
        async def make_request():
            return await self.client.get(url, headers=headers, params=params)
        
        return await self.circuit_breaker.call_async(make_request)
    
    async def post(
        self,
        path: str,
        json: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> httpx.Response:
        """POST request with circuit breaker."""
        url = f"{self.base_url}{path}"
        
        async def make_request():
            return await self.client.post(url, json=json, headers=headers)
        
        return await self.circuit_breaker.call_async(make_request)
    
    async def put(
        self,
        path: str,
        json: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> httpx.Response:
        """PUT request with circuit breaker."""
        url = f"{self.base_url}{path}"
        
        async def make_request():
            return await self.client.put(url, json=json, headers=headers)
        
        return await self.circuit_breaker.call_async(make_request)
    
    async def delete(
        self,
        path: str,
        headers: Optional[Dict] = None
    ) -> httpx.Response:
        """DELETE request with circuit breaker."""
        url = f"{self.base_url}{path}"
        
        async def make_request():
            return await self.client.delete(url, headers=headers)
        
        return await self.circuit_breaker.call_async(make_request)
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()


# Service clients
user_service_client = ServiceClient(
    base_url="http://localhost:8001",
    circuit_breaker=user_service_breaker
)

product_service_client = ServiceClient(
    base_url="http://localhost:8002",
    circuit_breaker=product_service_breaker
)

order_service_client = ServiceClient(
    base_url="http://localhost:8003",
    circuit_breaker=order_service_breaker
)

