#!/bin/bash

# ===========================================
# User Service - API Testing Script
# Tests all endpoints manually
# ===========================================

BASE_URL="http://localhost:8001"

echo "🧪 Testing User Service API"
echo "======================================"
echo ""

# Test 1: Health Check
echo "1️⃣  Testing Health Check..."
curl -s $BASE_URL/health | jq '.' 2>/dev/null || curl -s $BASE_URL/health
echo ""
echo ""

# Test 2: Register User
echo "2️⃣  Testing User Registration..."
REGISTER_RESPONSE=$(curl -s -X POST $BASE_URL/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "SecurePass123",
    "first_name": "Test",
    "last_name": "User"
  }')

echo "$REGISTER_RESPONSE" | jq '.' 2>/dev/null || echo "$REGISTER_RESPONSE"
echo ""
echo ""

# Test 3: Login
echo "3️⃣  Testing Login..."
LOGIN_RESPONSE=$(curl -s -X POST $BASE_URL/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "SecurePass123"
  }')

echo "$LOGIN_RESPONSE" | jq '.' 2>/dev/null || echo "$LOGIN_RESPONSE"

# Extract token
TOKEN=$(echo "$LOGIN_RESPONSE" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
echo ""
echo "🔑 Access Token: ${TOKEN:0:50}..."
echo ""
echo ""

# Test 4: Get Current User
echo "4️⃣  Testing Get Current User (with token)..."
curl -s $BASE_URL/api/v1/users/me \
  -H "Authorization: Bearer $TOKEN" | jq '.' 2>/dev/null || curl -s $BASE_URL/api/v1/users/me -H "Authorization: Bearer $TOKEN"
echo ""
echo ""

# Test 5: Update Profile
echo "5️⃣  Testing Update Profile..."
curl -s -X PUT $BASE_URL/api/v1/users/me \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Updated",
    "phone": "+84901234567"
  }' | jq '.' 2>/dev/null || curl -s -X PUT $BASE_URL/api/v1/users/me -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{"first_name":"Updated","phone":"+84901234567"}'
echo ""
echo ""

# Test 6: Get User Without Token (should fail)
echo "6️⃣  Testing Protected Endpoint Without Token (should fail 403)..."
FAIL_RESPONSE=$(curl -s -w "\n%{http_code}" $BASE_URL/api/v1/users/me)
echo "$FAIL_RESPONSE"
echo ""
echo ""

echo "======================================"
echo "✅ All manual tests completed!"
echo ""
echo "📖 For more tests, visit: http://localhost:8001/docs"

