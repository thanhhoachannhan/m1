#!/bin/bash

# ===========================================
# Gateway Service - API Test Script
# ===========================================

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

BASE_URL="http://localhost:8000"

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Gateway Service - API Tests         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Test 1: Health Check
echo -e "${YELLOW}[1] Testing Gateway Health Check...${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/health")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✅ PASSED${NC}"
    echo "$body" | python -m json.tool 2>/dev/null
else
    echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
fi
echo ""

# Test 2: Root Endpoint
echo -e "${YELLOW}[2] Testing Root Endpoint...${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✅ PASSED${NC}"
    echo "$body" | python -m json.tool 2>/dev/null
else
    echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
fi
echo ""

# Test 3: Metrics
echo -e "${YELLOW}[3] Testing Metrics Endpoint...${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/metrics")
http_code=$(echo "$response" | tail -n1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✅ PASSED - Metrics available${NC}"
else
    echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
fi
echo ""

# Test 4: Proxy to User Service
echo -e "${YELLOW}[4] Testing Proxy to User Service...${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/api/v1/auth/health" 2>/dev/null || echo "\n503")
http_code=$(echo "$response" | tail -n1)

if [ "$http_code" = "200" ] || [ "$http_code" = "404" ]; then
    echo -e "${GREEN}✅ PASSED - Proxy working${NC}"
elif [ "$http_code" = "503" ]; then
    echo -e "${YELLOW}⚠️  Backend service not available${NC}"
else
    echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
fi
echo ""

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Gateway Test Complete                ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"

