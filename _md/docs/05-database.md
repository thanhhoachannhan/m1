# 🗄️ Database Schema Chi Tiết

> **Mục đích:** Mô tả đầy đủ database schema, relationships, indexes, và constraints.

---

## 📊 Database Strategy

### Database Per Service

Mỗi service có database riêng (microservices pattern):

- **user_db** - User Service
- **product_db** - Product Service  
- **order_db** - Order Service

**Lợi ích:**
- ✅ Service independence
- ✅ Technology flexibility (có thể dùng DB khác nhau)
- ✅ Scalability (scale từng DB riêng)
- ✅ Failure isolation

---

## 👤 User Service Database (`user_db`)

### Table: `users`

**Mô tả:** Lưu thông tin tất cả users (customer, vendor, admin)

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    role VARCHAR(20) NOT NULL DEFAULT 'customer', 
    -- Possible values: 'customer', 'vendor', 'admin'
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_login TIMESTAMP WITH TIME ZONE
);

-- Indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_created_at ON users(created_at DESC);

-- Trigger để auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

**Columns:**

| Column | Type | Constraints | Mô Tả |
|--------|------|-------------|-------|
| id | UUID | PRIMARY KEY | Unique identifier |
| email | VARCHAR(255) | UNIQUE, NOT NULL | Email address |
| username | VARCHAR(100) | UNIQUE, NOT NULL | Username (lowercase) |
| password_hash | VARCHAR(255) | NOT NULL | Bcrypt hashed password |
| first_name | VARCHAR(100) | | Họ |
| last_name | VARCHAR(100) | | Tên |
| phone | VARCHAR(20) | | Số điện thoại |
| role | VARCHAR(20) | NOT NULL | customer, vendor, admin |
| is_active | BOOLEAN | DEFAULT TRUE | Account active? |
| is_verified | BOOLEAN | DEFAULT FALSE | Email verified? |
| created_at | TIMESTAMPTZ | DEFAULT NOW() | Ngày tạo |
| updated_at | TIMESTAMPTZ | DEFAULT NOW() | Ngày cập nhật |
| last_login | TIMESTAMPTZ | | Lần login cuối |

**Business Rules:**
- email: Unique, lowercase, valid format
- username: Unique, lowercase, 3-100 chars
- password_hash: Bcrypt with salt rounds = 12
- role: Enum check constraint
- Default role = 'customer'

---

### Table: `vendor_profiles`

**Mô tả:** Thông tin bổ sung cho vendors (1:1 relationship với users)

```sql
CREATE TABLE vendor_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    business_name VARCHAR(255) NOT NULL,
    business_address TEXT,
    tax_id VARCHAR(50) UNIQUE,
    bank_account VARCHAR(100),
    bank_name VARCHAR(100),
    is_verified BOOLEAN DEFAULT FALSE,
    verification_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_vendor_profiles_user_id ON vendor_profiles(user_id);
CREATE INDEX idx_vendor_profiles_is_verified ON vendor_profiles(is_verified);
CREATE INDEX idx_vendor_profiles_tax_id ON vendor_profiles(tax_id);

-- Trigger
CREATE TRIGGER update_vendor_profiles_updated_at
    BEFORE UPDATE ON vendor_profiles
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

**Columns:**

| Column | Type | Constraints | Mô Tả |
|--------|------|-------------|-------|
| id | UUID | PRIMARY KEY | Unique identifier |
| user_id | UUID | UNIQUE, FK → users(id) | Link to user |
| business_name | VARCHAR(255) | NOT NULL | Tên shop/doanh nghiệp |
| business_address | TEXT | | Địa chỉ kinh doanh |
| tax_id | VARCHAR(50) | UNIQUE | Mã số thuế |
| bank_account | VARCHAR(100) | | Số tài khoản |
| bank_name | VARCHAR(100) | | Tên ngân hàng |
| is_verified | BOOLEAN | DEFAULT FALSE | Admin đã duyệt? |
| verification_notes | TEXT | | Ghi chú khi duyệt/từ chối |
| created_at | TIMESTAMPTZ | | Ngày tạo |
| updated_at | TIMESTAMPTZ | | Ngày cập nhật |

---

## 📦 Product Service Database (`product_db`)

### Table: `categories`

**Mô tả:** Danh mục sản phẩm (nested categories - self-referencing)

```sql
CREATE TABLE categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    parent_id UUID REFERENCES categories(id) ON DELETE SET NULL,
    display_order INT DEFAULT 0,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_categories_slug ON categories(slug);
CREATE INDEX idx_categories_parent_id ON categories(parent_id);
CREATE INDEX idx_categories_display_order ON categories(display_order);
CREATE INDEX idx_categories_is_active ON categories(is_active);

-- Trigger
CREATE TRIGGER update_categories_updated_at
    BEFORE UPDATE ON categories
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

**Example Data:**
```
Electronics (parent_id: NULL)
├── Phones (parent_id: Electronics.id)
│   ├── iPhone (parent_id: Phones.id)
│   └── Android (parent_id: Phones.id)
└── Laptops (parent_id: Electronics.id)
```

---

### Table: `products`

**Mô tả:** Sản phẩm từ vendors

```sql
CREATE TABLE products (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    vendor_id UUID NOT NULL, -- Reference to users.id (NOT FK - cross-service)
    category_id UUID REFERENCES categories(id) ON DELETE SET NULL,
    name VARCHAR(255) NOT NULL,
    slug VARCHAR(255) UNIQUE NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL CHECK (price > 0),
    compare_price DECIMAL(10, 2) CHECK (compare_price >= price),
    cost_per_item DECIMAL(10, 2),
    sku VARCHAR(100) UNIQUE,
    barcode VARCHAR(100),
    quantity INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    track_quantity BOOLEAN DEFAULT TRUE,
    weight DECIMAL(10, 2), -- kg
    dimensions JSONB, -- {length, width, height} in cm
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_products_vendor_id ON products(vendor_id);
CREATE INDEX idx_products_category_id ON products(category_id);
CREATE INDEX idx_products_slug ON products(slug);
CREATE INDEX idx_products_sku ON products(sku);
CREATE INDEX idx_products_is_active ON products(is_active);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_products_created_at ON products(created_at DESC);

-- Full-text search index
CREATE INDEX idx_products_name_fts ON products USING gin(to_tsvector('english', name));
CREATE INDEX idx_products_description_fts ON products USING gin(to_tsvector('english', description));

-- Trigger
CREATE TRIGGER update_products_updated_at
    BEFORE UPDATE ON products
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

**Columns:**

| Column | Type | Constraints | Mô Tả |
|--------|------|-------------|-------|
| id | UUID | PRIMARY KEY | Unique identifier |
| vendor_id | UUID | NOT NULL | Reference to users.id |
| category_id | UUID | FK → categories(id) | Danh mục |
| name | VARCHAR(255) | NOT NULL | Tên sản phẩm |
| slug | VARCHAR(255) | UNIQUE | URL-friendly name |
| description | TEXT | | Mô tả chi tiết |
| price | DECIMAL(10,2) | > 0 | Giá bán (VND) |
| compare_price | DECIMAL(10,2) | >= price | Giá gốc (để hiện giảm) |
| cost_per_item | DECIMAL(10,2) | | Giá vốn |
| sku | VARCHAR(100) | UNIQUE | Stock Keeping Unit |
| barcode | VARCHAR(100) | | Mã vạch |
| quantity | INTEGER | >= 0 | Số lượng trong kho |
| track_quantity | BOOLEAN | | Có track inventory? |
| weight | DECIMAL(10,2) | | Khối lượng (kg) |
| dimensions | JSONB | | {length, width, height} |
| is_active | BOOLEAN | | Đang bán? |

**Dimensions JSONB Format:**
```json
{
  "length": 30.5,
  "width": 20.0,
  "height": 5.0,
  "unit": "cm"
}
```

---

### Table: `product_images`

**Mô tả:** Ảnh sản phẩm (1:N relationship với products)

```sql
CREATE TABLE product_images (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id UUID NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    url TEXT NOT NULL, -- MinIO URL
    alt_text VARCHAR(255),
    position INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_product_images_product_id ON product_images(product_id);
CREATE INDEX idx_product_images_position ON product_images(product_id, position);
```

**Business Rules:**
- position = 0: Primary image (hiển thị đầu tiên)
- Multiple images per product
- Max 10 images per product (enforce ở application layer)

---

## 🛒 Order Service Database (`order_db`)

### Table: `orders`

**Mô tả:** Đơn hàng từ customers

```sql
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    customer_id UUID NOT NULL, -- Reference to users.id
    order_number VARCHAR(50) UNIQUE NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    -- Status: pending, confirmed, processing, shipped, delivered, cancelled
    
    -- Pricing
    subtotal DECIMAL(10, 2) NOT NULL,
    tax_amount DECIMAL(10, 2) DEFAULT 0,
    shipping_amount DECIMAL(10, 2) DEFAULT 0,
    discount_amount DECIMAL(10, 2) DEFAULT 0,
    total_amount DECIMAL(10, 2) NOT NULL,
    
    -- Payment
    payment_method VARCHAR(50),
    -- Method: cod, card, bank_transfer
    payment_status VARCHAR(20) DEFAULT 'pending',
    -- Status: pending, paid, failed, refunded
    
    -- Addresses (JSONB)
    shipping_address JSONB NOT NULL,
    billing_address JSONB,
    
    -- Additional
    notes TEXT,
    tracking_number VARCHAR(100),
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_orders_customer_id ON orders(customer_id);
CREATE INDEX idx_orders_order_number ON orders(order_number);
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_payment_status ON orders(payment_status);
CREATE INDEX idx_orders_created_at ON orders(created_at DESC);

-- Trigger
CREATE TRIGGER update_orders_updated_at
    BEFORE UPDATE ON orders
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
```

**Address JSONB Format:**
```json
{
  "full_name": "Nguyễn Văn A",
  "phone": "0901234567",
  "address_line1": "123 Đường ABC",
  "address_line2": "Phường XYZ",
  "city": "Hồ Chí Minh",
  "district": "Quận 1",
  "ward": "Phường Bến Nghé",
  "postal_code": "700000",
  "country": "Vietnam"
}
```

---

### Table: `order_items`

**Mô tả:** Chi tiết sản phẩm trong đơn hàng (1:N với orders)

```sql
CREATE TABLE order_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    order_id UUID NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    
    -- References (cross-service)
    product_id UUID NOT NULL, -- Reference to products.id
    vendor_id UUID NOT NULL,  -- Reference to users.id
    
    -- Snapshot data (giá tại thời điểm đặt hàng)
    product_name VARCHAR(255) NOT NULL,
    product_sku VARCHAR(100),
    product_image TEXT,
    
    -- Pricing
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price DECIMAL(10, 2) NOT NULL,
    total_price DECIMAL(10, 2) NOT NULL,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_order_items_order_id ON order_items(order_id);
CREATE INDEX idx_order_items_product_id ON order_items(product_id);
CREATE INDEX idx_order_items_vendor_id ON order_items(vendor_id);

-- Check constraint
ALTER TABLE order_items 
ADD CONSTRAINT check_total_price 
CHECK (total_price = unit_price * quantity);
```

**Why Snapshot Data?**
- Giá sản phẩm có thể thay đổi sau khi đặt hàng
- Order phải giữ nguyên giá cũ
- Lưu product_name, product_sku tại thời điểm đặt

---

## 🔗 Cross-Service Relationships

### Visualization

```
┌─────────────┐
│   users     │ (user_db)
│  - id (PK)  │
└──────┬──────┘
       │
       │ Referenced by (NOT FK):
       │
       ├─────────────────────┐
       │                     │
       ▼                     ▼
┌─────────────┐      ┌─────────────┐
│  products   │      │   orders    │
│  vendor_id  │      │customer_id  │
│  (product_db)│     │  (order_db) │
└──────┬──────┘      └──────┬──────┘
       │                    │
       │ Referenced by:     │
       │                    │
       ▼                    ▼
┌─────────────┐      ┌─────────────┐
│order_items  │      │order_items  │
│ product_id  │      │  order_id   │
│ vendor_id   │      │  (FK)       │
│ (order_db)  │      └─────────────┘
└─────────────┘
```

**Key Points:**
- ✅ Foreign keys TRONG cùng database
- ❌ KHÔNG có foreign keys GIỮA các databases
- ✅ References cross-service bằng UUID (application level validation)

---

## 📊 Sample Data

### Users
```sql
INSERT INTO users (id, email, username, password_hash, first_name, last_name, role, is_verified) VALUES
('550e8400-e29b-41d4-a716-446655440000', 'admin@shop.com', 'admin', '$2b$12$...', 'Admin', 'User', 'admin', TRUE),
('660e8400-e29b-41d4-a716-446655440001', 'vendor1@shop.com', 'vendor1', '$2b$12$...', 'Shop', 'A', 'vendor', TRUE),
('770e8400-e29b-41d4-a716-446655440002', 'customer@shop.com', 'customer1', '$2b$12$...', 'Nguyễn', 'A', 'customer', TRUE);
```

### Categories
```sql
INSERT INTO categories (id, name, slug, parent_id) VALUES
('111e8400-e29b-41d4-a716-446655440000', 'Electronics', 'electronics', NULL),
('222e8400-e29b-41d4-a716-446655440000', 'Phones', 'phones', '111e8400-e29b-41d4-a716-446655440000'),
('333e8400-e29b-41d4-a716-446655440000', 'Laptops', 'laptops', '111e8400-e29b-41d4-a716-446655440000');
```

### Products
```sql
INSERT INTO products (id, vendor_id, category_id, name, slug, price, quantity, sku) VALUES
('aaa-product-1', '660e8400-e29b-41d4-a716-446655440001', '222e8400-e29b-41d4-a716-446655440000', 
 'iPhone 15 Pro', 'iphone-15-pro', 29990000, 50, 'IP15-PRO-001');
```

---

## 🔧 Maintenance Scripts

### Cleanup Old Data
```sql
-- Delete orders older than 2 years
DELETE FROM orders 
WHERE created_at < NOW() - INTERVAL '2 years' 
AND status IN ('delivered', 'cancelled');

-- Delete unverified users older than 30 days
DELETE FROM users 
WHERE is_verified = FALSE 
AND created_at < NOW() - INTERVAL '30 days';
```

### Database Vacuum
```sql
-- Reclaim storage
VACUUM ANALYZE users;
VACUUM ANALYZE products;
VACUUM ANALYZE orders;
```

---

## 📈 Performance Optimization

### Query Optimization Tips

1. **Use indexes:**
   - WHERE clauses → Index those columns
   - JOIN columns → Index foreign keys
   - ORDER BY → Index sort columns

2. **Avoid N+1 queries:**
   - Use JOINs hoặc batch queries
   - SQLAlchemy: `joinedload()`, `selectinload()`

3. **Pagination:**
   - Always use LIMIT/OFFSET
   - Index on sort column

4. **Full-text search:**
   - Use GIN indexes for text search
   - `to_tsvector()` + `to_tsquery()`

---

**Tiếp theo:** Đọc `05-api-specification.md` để hiểu API endpoints chi tiết.

