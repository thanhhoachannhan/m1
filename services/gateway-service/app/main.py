"""API Gateway Service - FastAPI Application"""
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
import logging
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

from .routes import proxy

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Prometheus metrics
GATEWAY_REQUESTS = Counter(
    'gateway_requests_total',
    'Total requests through gateway',
    ['method', 'service', 'status']
)

REQUEST_DURATION = Histogram(
    'gateway_request_duration_seconds',
    'Request duration through gateway',
    ['service']
)

# Create FastAPI app
app = FastAPI(
    title="API Gateway",
    description="E-commerce API Gateway with JWT, Circuit Breaker, and Proxy",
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

# Include proxy routes
app.include_router(proxy.router)


@app.on_event("startup")
async def startup_event():
    """Startup event handler."""
    logger.info("🚀 API Gateway starting up...")
    logger.info("   Connecting to backend services:")
    logger.info("   • User Service:    http://localhost:8001")
    logger.info("   • Product Service: http://localhost:8002")
    logger.info("   • Order Service:   http://localhost:8003")


@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown event handler."""
    logger.info("⏹️  API Gateway shutting down...")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "api-gateway",
        "version": "1.0.0"
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "api-gateway",
        "version": "1.0.0",
        "status": "running",
        "routes": {
            "auth": "/api/v1/auth/*",
            "products": "/api/v1/products/*",
            "orders": "/api/v1/orders/*"
        }
    }


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

