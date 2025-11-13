# 🔌 API Specification - Tất Cả Endpoints

> **Mục đích:** Liệt kê đầy đủ tất cả API endpoints với request/response format, status codes, và examples.

---

## 🌐 Base URLs

### Development
- **API Gateway:** `http://localhost/api/v1`
- **User Service:** `http://localhost:8001/api/v1`
- **Product Service:** `http://localhost:8002/api/v1`
- **Order Service:** `http://localhost:8003/api/v1`

### Production
- **API Gateway:** `https://api.yourdomain.com/api/v1`

**Recommended:** Luôn gọi qua API Gateway, không gọi trực tiếp services.

---

## 🔐 Authentication

### Header Format
```http
Authorization: Bearer <access_token>
```

### Token Types
- **Access Token:** Exp 30 phút, dùng cho API calls
- **Refresh Token:** Exp 7 ngày, dùng để renew access token

---

## 👤 User Service APIs

### Authentication Endpoints

#### POST `/auth/register` - Đăng ký

**Request:**
```json
{
  "email": "user@example.com",
  "username": "johndoe",
  "password": "SecurePass123",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "0901234567",
  "role": "customer"
}
```

**Response (201 Created):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "username": "johndoe",
  "first_name": "John",
  "last_name": "Doe",
  "role": "customer",
  "is_active": true,
  "is_verified": false,
  "created_at": "2024-01-01T00:00:00Z"
}
```

**Errors:**
- `400 Bad Request` - Invalid input (email format, weak password)
- `409 Conflict` - Email/username đã tồn tại

---

#### POST `/auth/login` - Đăng nhập

**Request:**
```json
{
  "username": "johndoe",
  "password": "SecurePass123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Errors:**
- `400 Bad Request` - Missing fields
- `401 Unauthorized` - Wrong credentials
- `429 Too Many Requests` - Too many failed attempts (5 lần/15 phút)

---

#### POST `/auth/refresh` - Refresh token

**Request:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**Errors:**
- `401 Unauthorized` - Invalid refresh token

---

#### POST `/auth/logout` - Đăng xuất

**Headers:**
```http
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "message": "Successfully logged out"
}
```

---

### User Management Endpoints

#### GET `/users/me` - Get current user

**Headers:**
```http
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "username": "johndoe",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "0901234567",
  "role": "customer",
  "is_active": true,
  "is_verified": false,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

**Errors:**
- `401 Unauthorized` - Missing/invalid token

---

#### PUT `/users/me` - Update profile

**Headers:**
```http
Authorization: Bearer <access_token>
```

**Request:**
```json
{
  "first_name": "John",
  "last_name": "Smith",
  "phone": "0912345678"
}
```

**Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "username": "johndoe",
  "first_name": "John",
  "last_name": "Smith",
  "phone": "0912345678",
  "role": "customer",
  "updated_at": "2024-01-02T10:30:00Z"
}
```

---

#### GET `/users/{user_id}` - Get user by ID (Admin only)

**Headers:**
```http
Authorization: Bearer <admin_token>
```

**Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "username": "johndoe",
  "role": "customer",
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z"
}
```

**Errors:**
- `403 Forbidden` - Not admin
- `404 Not Found` - User not found

---

### Vendor Management Endpoints

#### POST `/vendors/register` - Đăng ký vendor

**Request:**
```json
{
  "email": "vendor@shop.com",
  "username": "shopABC",
  "password": "SecurePass123",
  "first_name": "Shop",
  "last_name": "ABC",
  "phone": "0901234567",
  "business_name": "Shop ABC Official",
  "business_address": "123 Nguyễn Huệ, Q1, TP.HCM",
  "tax_id": "0123456789",
  "bank_account": "1234567890",
  "bank_name": "Vietcombank"
}
```

**Response (201 Created):**
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440001",
  "username": "shopABC",
  "email": "vendor@shop.com",
  "role": "vendor",
  "is_verified": false,
  "vendor_profile": {
    "business_name": "Shop ABC Official",
    "is_verified": false
  },
  "message": "Đăng ký thành công. Tài khoản đang chờ admin duyệt."
}
```

---

#### POST `/vendors/{vendor_id}/approve` - Admin duyệt vendor

**Headers:**
```http
Authorization: Bearer <admin_token>
```

**Request:**
```json
{
  "action": "approve",
  "reason": "Thông tin hợp lệ"
}
```

**Response (200 OK):**
```json
{
  "vendor_id": "660e8400-e29b-41d4-a716-446655440001",
  "business_name": "Shop ABC Official",
  "action": "approve",
  "is_verified": true,
  "message": "Vendor đã được duyệt thành công"
}
```

---

## 📦 Product Service APIs

### Product Endpoints

#### GET `/products` - List products (Public)

**Query Parameters:**
- `page` (int, default=1)
- `limit` (int, default=20, max=100)
- `search` (string) - Tìm theo tên
- `category_id` (UUID)
- `vendor_id` (UUID)
- `min_price` (float)
- `max_price` (float)
- `sort_by` (string: created_at, price, name)
- `order` (string: asc, desc)

**Example Request:**
```http
GET /products?search=iphone&min_price=10000000&max_price=30000000&sort_by=price&order=asc&page=1&limit=20
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "aaa-product-1",
      "vendor_id": "660e8400-e29b-41d4-a716-446655440001",
      "vendor_name": "Shop ABC",
      "category_id": "222e8400-e29b-41d4-a716-446655440000",
      "category_name": "Phones",
      "name": "iPhone 15 Pro",
      "slug": "iphone-15-pro",
      "description": "iPhone 15 Pro 256GB...",
      "price": 29990000,
      "compare_price": 34990000,
      "discount_percent": 14.29,
      "sku": "IP15-PRO-001",
      "quantity": 50,
      "is_active": true,
      "images": [
        {
          "url": "http://minio:9000/products/abc123.jpg",
          "alt_text": "iPhone 15 Pro",
          "position": 0
        }
      ],
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 25,
  "page": 1,
  "limit": 20,
  "pages": 2
}
```

---

#### GET `/products/{product_id}` - Get product detail

**Response (200 OK):**
```json
{
  "id": "aaa-product-1",
  "vendor_id": "660e8400-e29b-41d4-a716-446655440001",
  "vendor_name": "Shop ABC",
  "name": "iPhone 15 Pro",
  "slug": "iphone-15-pro",
  "description": "iPhone 15 Pro 256GB với chip A17 Pro...",
  "price": 29990000,
  "compare_price": 34990000,
  "discount_percent": 14.29,
  "sku": "IP15-PRO-001",
  "quantity": 50,
  "weight": 0.2,
  "dimensions": {
    "length": 15,
    "width": 7,
    "height": 0.8,
    "unit": "cm"
  },
  "category": {
    "id": "222e8400-e29b-41d4-a716-446655440000",
    "name": "Phones",
    "slug": "phones"
  },
  "images": [
    {
      "url": "http://minio:9000/products/abc123.jpg",
      "alt_text": "iPhone 15 Pro",
      "position": 0
    }
  ],
  "is_active": true,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

**Errors:**
- `404 Not Found` - Product not found

---

#### POST `/products` - Create product (Vendor only)

**Headers:**
```http
Authorization: Bearer <vendor_token>
Content-Type: multipart/form-data
```

**Request (multipart/form-data):**
```
name: iPhone 15 Pro
description: iPhone 15 Pro 256GB...
price: 29990000
compare_price: 34990000
sku: IP15-PRO-001
quantity: 50
category_id: 222e8400-e29b-41d4-a716-446655440000
weight: 0.2
images: [File, File, File]
```

**Response (201 Created):**
```json
{
  "id": "aaa-product-1",
  "vendor_id": "660e8400-e29b-41d4-a716-446655440001",
  "name": "iPhone 15 Pro",
  "slug": "iphone-15-pro",
  "price": 29990000,
  "sku": "IP15-PRO-001",
  "quantity": 50,
  "images": [
    {
      "url": "http://minio:9000/products/abc123.jpg",
      "position": 0
    }
  ],
  "created_at": "2024-01-01T00:00:00Z"
}
```

**Errors:**
- `400 Bad Request` - Invalid data (price <= 0, invalid image format)
- `403 Forbidden` - Not vendor hoặc vendor chưa verified
- `409 Conflict` - SKU đã tồn tại

---

#### PUT `/products/{product_id}` - Update product (Vendor only, own products)

**Headers:**
```http
Authorization: Bearer <vendor_token>
```

**Request:**
```json
{
  "name": "iPhone 15 Pro Max",
  "price": 32990000,
  "quantity": 100
}
```

**Response (200 OK):**
```json
{
  "id": "aaa-product-1",
  "name": "iPhone 15 Pro Max",
  "price": 32990000,
  "quantity": 100,
  "updated_at": "2024-01-02T10:00:00Z"
}
```

**Errors:**
- `403 Forbidden` - Not product owner
- `404 Not Found` - Product not found

---

#### DELETE `/products/{product_id}` - Delete product

**Headers:**
```http
Authorization: Bearer <vendor_token>
```

**Response (204 No Content)**

**Errors:**
- `403 Forbidden` - Not product owner
- `404 Not Found` - Product not found

---

#### PATCH `/products/{product_id}/inventory` - Update inventory

**Headers:**
```http
Authorization: Bearer <vendor_token>
```

**Request:**
```json
{
  "operation": "increment",
  "quantity": 50
}
```

**Operations:**
- `set` - Đặt quantity = value
- `increment` - Tăng quantity
- `decrement` - Giảm quantity

**Response (200 OK):**
```json
{
  "product_id": "aaa-product-1",
  "old_quantity": 50,
  "new_quantity": 100,
  "operation": "increment",
  "message": "Inventory updated successfully"
}
```

---

### Category Endpoints

#### GET `/categories` - List categories

**Response (200 OK):**
```json
[
  {
    "id": "111e8400-e29b-41d4-a716-446655440000",
    "name": "Electronics",
    "slug": "electronics",
    "description": "Electronic devices",
    "parent_id": null,
    "children": [
      {
        "id": "222e8400-e29b-41d4-a716-446655440000",
        "name": "Phones",
        "slug": "phones",
        "parent_id": "111e8400-e29b-41d4-a716-446655440000"
      }
    ]
  }
]
```

---

#### POST `/categories` - Create category (Admin only)

**Headers:**
```http
Authorization: Bearer <admin_token>
```

**Request:**
```json
{
  "name": "Laptops",
  "slug": "laptops",
  "description": "Laptop computers",
  "parent_id": "111e8400-e29b-41d4-a716-446655440000"
}
```

**Response (201 Created):**
```json
{
  "id": "333e8400-e29b-41d4-a716-446655440000",
  "name": "Laptops",
  "slug": "laptops",
  "parent_id": "111e8400-e29b-41d4-a716-446655440000",
  "created_at": "2024-01-01T00:00:00Z"
}
```

---

## 🛒 Order Service APIs

### Order Endpoints

#### POST `/orders` - Create order (Customer only)

**Headers:**
```http
Authorization: Bearer <customer_token>
```

**Request:**
```json
{
  "items": [
    {
      "product_id": "aaa-product-1",
      "quantity": 2
    },
    {
      "product_id": "bbb-product-2",
      "quantity": 1
    }
  ],
  "shipping_address": {
    "full_name": "Nguyễn Văn A",
    "phone": "0901234567",
    "address_line1": "123 Nguyễn Huệ",
    "address_line2": "Phường Bến Nghé",
    "city": "Hồ Chí Minh",
    "district": "Quận 1",
    "ward": "Phường Bến Nghé",
    "postal_code": "700000"
  },
  "payment_method": "cod",
  "notes": "Giao hàng giờ hành chính"
}
```

**Response (201 Created):**
```json
{
  "id": "order-uuid-1",
  "order_number": "ORD-20240101-001",
  "customer_id": "770e8400-e29b-41d4-a716-446655440002",
  "status": "pending",
  "subtotal": 59980000,
  "tax_amount": 5998000,
  "shipping_amount": 30000,
  "discount_amount": 0,
  "total_amount": 66008000,
  "payment_method": "cod",
  "payment_status": "pending",
  "items": [
    {
      "id": "item-1",
      "product_id": "aaa-product-1",
      "vendor_id": "660e8400-e29b-41d4-a716-446655440001",
      "product_name": "iPhone 15 Pro",
      "product_sku": "IP15-PRO-001",
      "quantity": 2,
      "unit_price": 29990000,
      "total_price": 59980000
    }
  ],
  "shipping_address": { /* same as request */ },
  "created_at": "2024-01-01T10:30:00Z"
}
```

**Errors:**
- `400 Bad Request` - Invalid data, product hết hàng
- `404 Not Found` - Product không tồn tại
- `409 Conflict` - Race condition (product vừa hết hàng)

---

#### GET `/orders` - List customer's orders

**Headers:**
```http
Authorization: Bearer <customer_token>
```

**Query Parameters:**
- `page` (int, default=1)
- `limit` (int, default=20)
- `status` (string: pending, confirmed, shipped, delivered, cancelled)

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": "order-uuid-1",
      "order_number": "ORD-20240101-001",
      "status": "pending",
      "total_amount": 66008000,
      "items_count": 2,
      "created_at": "2024-01-01T10:30:00Z"
    }
  ],
  "total": 10,
  "page": 1,
  "limit": 20,
  "pages": 1
}
```

---

#### GET `/orders/{order_id}` - Get order detail

**Headers:**
```http
Authorization: Bearer <token>
```

**Response (200 OK):**
```json
{
  "id": "order-uuid-1",
  "order_number": "ORD-20240101-001",
  "customer_id": "770e8400-e29b-41d4-a716-446655440002",
  "status": "confirmed",
  "total_amount": 66008000,
  "items": [ /* full items */ ],
  "shipping_address": { /* address */ },
  "tracking_number": null,
  "created_at": "2024-01-01T10:30:00Z",
  "updated_at": "2024-01-01T14:00:00Z"
}
```

**Errors:**
- `403 Forbidden` - Not order owner (customer/vendor with items/admin)
- `404 Not Found` - Order not found

---

#### PATCH `/orders/{order_id}/status` - Update order status

**Headers:**
```http
Authorization: Bearer <vendor_token>
```

**Request:**
```json
{
  "status": "shipped",
  "tracking_number": "VD123456789"
}
```

**Response (200 OK):**
```json
{
  "id": "order-uuid-1",
  "order_number": "ORD-20240101-001",
  "old_status": "processing",
  "new_status": "shipped",
  "tracking_number": "VD123456789",
  "updated_at": "2024-01-02T09:00:00Z",
  "message": "Order status updated successfully"
}
```

**Errors:**
- `400 Bad Request` - Invalid status transition
- `403 Forbidden` - Not authorized (vendor không có items trong order)

---

#### GET `/orders/vendor/me` - Get vendor's orders

**Headers:**
```http
Authorization: Bearer <vendor_token>
```

**Query Parameters:** Same as customer orders

**Response:** Orders chứa items của vendor

---

## 🔍 Common Response Formats

### Success Response
```json
{
  "data": { /* resource data */ }
}
```

### Error Response
```json
{
  "error": "Error message",
  "detail": "Detailed error description",
  "status_code": 400
}
```

### Validation Error Response
```json
{
  "error": "Validation error",
  "details": [
    {
      "field": "email",
      "message": "Email không hợp lệ"
    },
    {
      "field": "password",
      "message": "Mật khẩu phải có ít nhất 8 ký tự"
    }
  ],
  "status_code": 400
}
```

---

## 📊 HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Request thành công (GET, PUT, PATCH) |
| 201 | Created | Resource đã tạo (POST) |
| 204 | No Content | Request thành công, no body (DELETE) |
| 400 | Bad Request | Invalid input, validation error |
| 401 | Unauthorized | Missing/invalid token |
| 403 | Forbidden | Không có quyền |
| 404 | Not Found | Resource không tồn tại |
| 409 | Conflict | Resource đã tồn tại (duplicate) |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Service down/timeout |

---

## 🧪 Testing với cURL

### Register
```bash
curl -X POST http://localhost/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "SecurePass123",
    "first_name": "Test",
    "last_name": "User",
    "role": "customer"
  }'
```

### Login
```bash
curl -X POST http://localhost/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "SecurePass123"
  }'
```

### Get Products
```bash
curl http://localhost/api/v1/products?search=iphone&page=1&limit=10
```

### Create Order
```bash
curl -X POST http://localhost/api/v1/orders \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "items": [{"product_id": "aaa-product-1", "quantity": 1}],
    "shipping_address": {...},
    "payment_method": "cod"
  }'
```

---

**Tiếp theo:** Đọc `07-frontend.md` để hiểu frontend implementation.

