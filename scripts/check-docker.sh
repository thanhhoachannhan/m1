#!/bin/bash

# ===========================================
# Docker Status Check Script
# ===========================================

echo "🔍 Checking Docker status..."
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    echo "   Please install Docker Desktop: https://www.docker.com/products/docker-desktop"
    exit 1
fi

echo "✅ Docker is installed: $(docker --version)"

# Check if Docker daemon is running
if ! docker ps &> /dev/null; then
    echo "❌ Docker Desktop is not running"
    echo ""
    echo "📋 To fix this:"
    echo "   1. Start Docker Desktop application"
    echo "   2. Wait for Docker to be ready (whale icon in system tray)"
    echo "   3. Run this script again"
    exit 1
fi

echo "✅ Docker daemon is running"

# Check Docker Compose
if ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not available"
    exit 1
fi

echo "✅ Docker Compose is available: $(docker compose version --short)"

echo ""
echo "🎉 Docker is ready! You can now run:"
echo "   make infra-up"

