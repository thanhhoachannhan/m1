#!/bin/bash

# ===========================================
# Order Service - API Test Script
# Quick API endpoint testing
# ===========================================

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

BASE_URL="http://localhost:8003"

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Order Service - API Tests           ║${NC}"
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

# Test 4: API Docs
echo -e "${YELLOW}[4] Testing API Docs...${NC}"
response=$(curl -s -w "\n%{http_code}" "$BASE_URL/docs")
http_code=$(echo "$response" | tail -n1)

if [ "$http_code" = "200" ]; then
    echo -e "${GREEN}✅ PASSED - Swagger UI available${NC}"
else
    echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
fi
echo ""

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   API Test Complete                    ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"

