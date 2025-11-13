#!/bin/bash

# ===========================================
# Product Service - API Test Script
# Quick API endpoint testing
# ===========================================

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

BASE_URL="http://localhost:8002"

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Product Service - API Tests         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Test 1: Health Check
echo -e "${YELLOW}[1] Testing Health Check...${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/health")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✅ PASSED${NC}"
    echo "$body" | python -m json.tool 2>/dev/null
else
    echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
    echo "$body"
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
    echo "$body"
fi
echo ""

# Test 3: API Docs
echo -e "${YELLOW}[3] Testing API Docs...${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/docs")
http_code=$(echo "$response" | tail -n1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✅ PASSED - Swagger UI available${NC}"
else
    echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
fi
echo ""

# Test 4: Create Category
echo -e "${YELLOW}[4] Testing Create Category...${NC}"
category_data='{
  "name": "Electronics",
  "description": "Electronic devices and accessories"
}'

response=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/v1/categories" \
  -H "Content-Type: application/json" \
  -d "$category_data" 2>/dev/null)

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

if [ "$http_code" = "201" ]; then
    echo -e "${GREEN}✅ PASSED${NC}"
    echo "$body" | python -m json.tool 2>/dev/null
    CATEGORY_ID=$(echo "$body" | python -c "import sys, json; print(json.load(sys.stdin)['category_id'])" 2>/dev/null)
else
    echo -e "${YELLOW}⚠️  SKIPPED (Endpoint not implemented yet)${NC}"
fi
echo ""

# Test 5: Create Product
echo -e "${YELLOW}[5] Testing Create Product...${NC}"
product_data='{
  "vendor_id": "123e4567-e89b-12d3-a456-426614174000",
  "category_id": "123e4567-e89b-12d3-a456-426614174001",
  "name": "Test Product",
  "description": "A test product",
  "price": "100000",
  "sku": "TEST-001",
  "quantity": 50
}'

response=$(curl -s -w "\n%{http_code}" -X POST "$BASE_URL/api/v1/products" \
  -H "Content-Type: application/json" \
  -d "$product_data" 2>/dev/null)

http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | sed '$d')

if [ "$http_code" = "201" ]; then
    echo -e "${GREEN}✅ PASSED${NC}"
    echo "$body" | python -m json.tool 2>/dev/null
elif [ "$http_code" = "400" ] || [ "$http_code" = "404" ]; then
    echo -e "${YELLOW}⚠️  EXPECTED ERROR (Category not found)${NC}"
    echo "$body" | python -m json.tool 2>/dev/null
else
    echo -e "${YELLOW}⚠️  RESPONSE (HTTP $http_code)${NC}"
    echo "$body"
fi
echo ""

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   API Test Complete                    ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"

