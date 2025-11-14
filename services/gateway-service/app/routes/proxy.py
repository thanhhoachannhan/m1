"""Proxy Routes to Backend Services"""
from fastapi import APIRouter, Request, HTTPException, status, Depends
from fastapi.responses import JSONResponse
import logging

from ..services.http_client import (
    user_service_client,
    product_service_client,
    order_service_client
)
from ..middleware.auth import security, AuthMiddleware

logger = logging.getLogger(__name__)

router = APIRouter()


@router.api_route("/api/v1/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_auth(path: str, request: Request):
    """Proxy auth requests to User Service."""
    try:
        # Get request body
        body = await request.json() if request.method in ["POST", "PUT"] else None
        
        # Forward to User Service
        if request.method == "POST":
            response = await user_service_client.post(
                f"/api/v1/auth/{path}",
                json=body
            )
        elif request.method == "GET":
            response = await user_service_client.get(
                f"/api/v1/auth/{path}",
                params=dict(request.query_params)
            )
        else:
            return JSONResponse(
                status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
                content={"detail": "Method not allowed"}
            )
        
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )
    
    except Exception as e:
        logger.error(f"❌ Error proxying to User Service: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="User Service unavailable"
        )


@router.api_route("/api/v1/products/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_products(path: str, request: Request):
    """Proxy product requests to Product Service."""
    try:
        body = await request.json() if request.method in ["POST", "PUT"] else None
        headers = dict(request.headers)
        
        if request.method == "GET":
            response = await product_service_client.get(
                f"/api/v1/products/{path}",
                headers=headers,
                params=dict(request.query_params)
            )
        elif request.method == "POST":
            response = await product_service_client.post(
                f"/api/v1/products/{path}",
                json=body,
                headers=headers
            )
        else:
            return JSONResponse(
                status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
                content={"detail": "Method not allowed"}
            )
        
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )
    
    except Exception as e:
        logger.error(f"❌ Error proxying to Product Service: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Product Service unavailable"
        )


@router.api_route("/api/v1/orders/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_orders(
    path: str,
    request: Request,
    credentials = Depends(security)
):
    """
    Proxy order requests to Order Service.
    Requires authentication.
    """
    try:
        # Validate JWT
        user = await AuthMiddleware.get_current_user(credentials)
        
        # Get request body
        body = await request.json() if request.method in ["POST", "PUT"] else None
        
        # Add user context to headers
        headers = dict(request.headers)
        headers["X-User-ID"] = str(user.get("user_id"))
        headers["X-User-Role"] = user.get("role")
        
        if request.method == "GET":
            response = await order_service_client.get(
                f"/api/v1/orders/{path}",
                headers=headers,
                params=dict(request.query_params)
            )
        elif request.method == "POST":
            response = await order_service_client.post(
                f"/api/v1/orders/{path}",
                json=body,
                headers=headers
            )
        else:
            return JSONResponse(
                status_code=status.HTTP_405_METHOD_NOT_ALLOWED,
                content={"detail": "Method not allowed"}
            )
        
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error proxying to Order Service: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Order Service unavailable"
        )

