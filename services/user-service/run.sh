#!/bin/bash

# ===========================================
# User Service - Run Script
# ===========================================

echo "🚀 Starting User Service..."
echo ""

# Set environment variables
export DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/user_db"
export JWT_SECRET_KEY="dev-secret-key-change-in-production-min-32-characters-long"
export JWT_ALGORITHM="HS256"
export REDIS_URL="redis://localhost:6379/0"
export ENVIRONMENT="development"
export DEBUG="true"
export LOG_LEVEL="INFO"

# Run database migrations
echo "📦 Running database migrations..."
uv run alembic upgrade head

echo ""
echo "✅ Migrations applied!"
echo ""

# Start FastAPI server
echo "🚀 Starting FastAPI server on port 8001..."
echo ""
echo "📋 Service URLs:"
echo "   • API Docs:     http://localhost:8001/docs"
echo "   • ReDoc:        http://localhost:8001/redoc"
echo "   • Health Check: http://localhost:8001/health"
echo ""
echo "Press Ctrl+C to stop"
echo ""

uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

