"""Order Service - FastAPI Application"""
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
import logging
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from .api.v1 import orders

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus metrics
REQUEST_COUNT = Counter(
    'order_service_requests_total',
    'Total requests to order service',
    ['method', 'endpoint', 'status']
)

# Create FastAPI app
app = FastAPI(
    title="Order Service",
    description="E-commerce Order Management Service",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(orders.router)


@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    logger.info("Order Service starting up...")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    logger.info("Order Service shutting down...")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "order-service"
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "order-service",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)

