# 🧠 Logic Nghiệp Vụ Chi Tiết Hệ Thống E-commerce Multi-Vendor

> **Mục đích:** File này mô tả chi tiết logic nghiệp vụ của từng chức năng, bao gồm quy tắc kinh doanh (business rules), validation, tính toán, và xử lý đặc biệt.

---

## 📋 Mục Lục

1. [User Management](#1-user-management)
2. [Vendor Management](#2-vendor-management)
3. [Product Management](#3-product-management)
4. [Cart Management](#4-cart-management)
5. [Order Processing](#5-order-processing)
6. [Notification System](#6-notification-system)
7. [Inventory Management](#7-inventory-management)
8. [Payment Processing](#8-payment-processing)

---

## 1. User Management

### 1.1 Đăng Ký Khách Hàng (Customer Registration)

#### Input
```typescript
{
  email: string
  username: string  
  password: string
  first_name: string
  last_name: string
  phone?: string
  role: "customer"
}
```

#### Business Rules & Validation

1. **Email Validation:**
   - Format: Phải đúng format email (regex: `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`)
   - Uniqueness: Check trong database → Nếu tồn tại → Raise `UserAlreadyExistsException`
   - Case-insensitive: Normalize về lowercase trước khi lưu

2. **Username Validation:**
   - Length: Min 3, Max 100 ký tự
   - Format: Chỉ cho phép chữ cái, số, underscore, hyphen
   - Uniqueness: Check trong database → Nếu tồn tại → Raise `UserAlreadyExistsException`
   - Case-insensitive: Normalize về lowercase

3. **Password Validation:**
   - Min length: 8 ký tự
   - Phải có ít nhất 1 chữ hoa (A-Z)
   - Phải có ít nhất 1 chữ thường (a-z)
   - Phải có ít nhất 1 số (0-9)
   - Nếu không đủ → Raise `WeakPasswordException`

4. **Phone Validation (Optional):**
   - Format: Số điện thoại Việt Nam hoặc international
   - Regex: `^(\+84|0)[0-9]{9,10}$`

#### Processing Logic

```
1. Validate input data (email, username, password)
   ↓
2. Check email uniqueness
   - Query: SELECT COUNT(*) FROM users WHERE email = ?
   - If count > 0 → Raise exception
   ↓
3. Check username uniqueness
   - Query: SELECT COUNT(*) FROM users WHERE username = ?
   - If count > 0 → Raise exception
   ↓
4. Hash password
   - Use bcrypt với salt rounds = 12
   - Store hashed password
   ↓
5. Create User entity
   - id: UUID auto-generated
   - email, username, first_name, last_name, phone
   - password_hash: từ bước 4
   - role: "customer"
   - is_active: true
   - is_verified: false (cần verify email)
   - created_at: NOW()
   ↓
6. Save to database
   - INSERT INTO users (...)
   - COMMIT transaction
   ↓
7. Emit UserRegisteredEvent
   - Event data: {user_id, email, username, role}
   - Publish to RabbitMQ (routing_key: "user.registered")
   ↓
8. Return User (without password_hash)
```

#### Output
```typescript
{
  id: UUID
  email: string
  username: string
  first_name: string
  last_name: string
  role: "customer"
  is_active: boolean
  is_verified: boolean
  created_at: datetime
}
```

#### Edge Cases & Error Handling

- **Duplicate email:** Status 409 Conflict, message: "Email đã được sử dụng"
- **Duplicate username:** Status 409 Conflict, message: "Username đã tồn tại"
- **Weak password:** Status 400 Bad Request, message: "Mật khẩu phải có ít nhất 8 ký tự, bao gồm chữ hoa, chữ thường và số"
- **Invalid email format:** Status 400 Bad Request, message: "Email không hợp lệ"
- **Database error:** Status 500 Internal Server Error, log error, rollback transaction

---

### 1.2 Đăng Nhập (Login/Authentication)

#### Input
```typescript
{
  username: string  // Có thể là username hoặc email
  password: string
}
```

#### Business Rules

1. **Login Attempts Limit:**
   - Max 5 lần thử sai trong 15 phút
   - Sau 5 lần → Lock tạm thời 15 phút
   - Sử dụng Redis để track: `login_attempts:{username}` với TTL = 900s

2. **Account Status Check:**
   - is_active phải = true
   - Nếu false → Raise `AccountDisabledException`

#### Processing Logic

```
1. Normalize username (lowercase)
   ↓
2. Check login attempts
   - Redis GET login_attempts:{username}
   - If attempts >= 5 → Raise "Too many login attempts. Try again in 15 minutes"
   ↓
3. Find user by username OR email
   - Query: SELECT * FROM users WHERE username = ? OR email = ?
   - If not found → Increment attempts → Raise `InvalidCredentialsException`
   ↓
4. Check account status
   - If is_active = false → Raise `AccountDisabledException`
   ↓
5. Verify password
   - bcrypt.verify(plain_password, stored_password_hash)
   - If not match → Increment attempts → Raise `InvalidCredentialsException`
   ↓
6. Reset login attempts
   - Redis DEL login_attempts:{username}
   ↓
7. Generate JWT tokens
   a) Access Token:
      - Payload: {sub: user_id, username, email, role, type: "access"}
      - Expiration: 30 minutes
      - Algorithm: HS256
      - Secret: JWT_SECRET_KEY
   
   b) Refresh Token:
      - Payload: {sub: user_id, type: "refresh"}
      - Expiration: 7 days
      - Algorithm: HS256
   ↓
8. Cache user session in Redis
   - Key: session:{user_id}
   - Value: {username, role, last_active}
   - TTL: 30 minutes (refresh on activity)
   ↓
9. Update last_login timestamp
   - UPDATE users SET last_login = NOW() WHERE id = user_id
   ↓
10. Return tokens
```

#### Output
```typescript
{
  access_token: string   // JWT token
  refresh_token: string  // JWT refresh token
  token_type: "bearer"
  expires_in: number     // Seconds (1800)
}
```

#### Edge Cases

- **Wrong password:** "Sai username hoặc mật khẩu" (không tiết lộ username tồn tại hay không)
- **Account disabled:** "Tài khoản đã bị vô hiệu hóa. Liên hệ admin."
- **Too many attempts:** "Quá nhiều lần đăng nhập sai. Vui lòng thử lại sau 15 phút."

---

## 2. Vendor Management

### 2.1 Đăng Ký Vendor (Vendor Registration)

#### Input
```typescript
{
  // User info (giống Customer)
  email: string
  username: string
  password: string
  first_name: string
  last_name: string
  phone: string       // Required cho vendor
  role: "vendor"
  
  // Vendor-specific info
  business_name: string
  business_address: string
  tax_id: string      // Mã số thuế
  bank_account: string
  bank_name: string
}
```

#### Business Rules

1. **Vendor Profile Validation:**
   - business_name: Required, min 3 chars, max 255
   - business_address: Required
   - tax_id: Required, unique, format: 10-14 số
   - bank_account: Required
   - phone: Required (không optional như customer)

2. **Verification Status:**
   - Default: is_verified = false
   - Vendor không thể bán hàng khi is_verified = false
   - Chỉ admin mới có quyền verify

#### Processing Logic

```
1-4. Giống Customer Registration (email, username, password validation)
   ↓
5. Validate vendor-specific fields
   - business_name: Not empty, min 3 chars
   - tax_id: Format check, uniqueness check
   - bank_account: Not empty
   ↓
6. Create User entity (role = "vendor", is_active = true, is_verified = false)
   ↓
7. Create VendorProfile entity
   - user_id: Link to User
   - business_name, business_address
   - tax_id (unique constraint)
   - bank_account, bank_name
   - is_verified: false
   - created_at: NOW()
   ↓
8. Save in transaction
   - BEGIN TRANSACTION
   - INSERT INTO users (...)
   - INSERT INTO vendor_profiles (...)
   - COMMIT
   ↓
9. Emit VendorRegisteredEvent
   - Routing key: "vendor.registered"
   - Data: {vendor_id, business_name, email}
   ↓
10. Send notification to admin
    - Notification: "Vendor mới đăng ký, cần duyệt: {business_name}"
    ↓
11. Return response
```

#### Output
```typescript
{
  id: UUID
  email: string
  username: string
  role: "vendor"
  is_verified: false
  vendor_profile: {
    business_name: string
    business_address: string
    tax_id: string
    bank_account: string
    is_verified: false
  }
  message: "Đăng ký thành công. Tài khoản đang chờ admin duyệt."
}
```

---

### 2.2 Admin Duyệt Vendor (Approve Vendor)

#### Input
```typescript
{
  vendor_id: UUID
  action: "approve" | "reject"
  reason?: string     // Required nếu reject
}
```

#### Business Rules

1. **Authorization:**
   - Chỉ user có role = "admin" mới được thực hiện
   - Check role trong JWT token

2. **Vendor Status:**
   - Vendor phải có is_verified = false
   - Nếu đã verified → Raise `VendorAlreadyVerifiedException`

3. **Approve Action:**
   - Set is_verified = true
   - Vendor có thể bắt đầu bán hàng

4. **Reject Action:**
   - Không thay đổi is_verified (giữ false)
   - Lưu reason vào log hoặc gửi cho vendor
   - Có thể cho phép vendor đăng ký lại với thông tin khác

#### Processing Logic

```
1. Verify admin role
   - Extract role from JWT
   - If role != "admin" → Raise 403 Forbidden
   ↓
2. Find vendor by ID
   - Query: SELECT * FROM users u 
            JOIN vendor_profiles vp ON u.id = vp.user_id
            WHERE u.id = ? AND u.role = 'vendor'
   - If not found → Raise 404 Not Found
   ↓
3. Check current status
   - If is_verified = true → Raise "Vendor đã được duyệt trước đó"
   ↓
4. Process action:

   IF action = "approve":
     a) Update status
        - UPDATE vendor_profiles SET is_verified = true WHERE user_id = ?
     b) Emit VendorApprovedEvent
        - Routing key: "vendor.approved"
        - Data: {vendor_id, business_name}
     c) Send notification email to vendor
        - Subject: "Chúc mừng! Tài khoản vendor đã được duyệt"
        - Body: "Bạn có thể bắt đầu bán hàng..."
     
   IF action = "reject":
     a) Log rejection reason
        - INSERT INTO vendor_verification_log (vendor_id, action, reason, admin_id, created_at)
     b) Send notification email to vendor
        - Subject: "Tài khoản vendor chưa được duyệt"
        - Body: "Lý do: {reason}. Vui lòng cập nhật thông tin..."
   ↓
5. Return response
```

#### Output
```typescript
{
  vendor_id: UUID
  business_name: string
  action: "approve" | "reject"
  is_verified: boolean
  message: string
}
```

---

## 3. Product Management

### 3.1 Tạo Sản Phẩm (Create Product)

#### Input
```typescript
{
  name: string
  description: string
  price: number           // Decimal(10,2)
  compare_price?: number  // Giá gốc (để hiện giảm giá)
  sku: string             // Unique product code
  quantity: number        // Số lượng trong kho
  category_id: UUID
  weight?: number         // kg
  dimensions?: {          // cm
    length: number
    width: number
    height: number
  }
  images: File[]          // Upload files
}
```

#### Business Rules

1. **Authorization:**
   - Chỉ user role = "vendor" và is_verified = true mới được tạo
   - Check trong middleware

2. **Price Validation:**
   - price > 0
   - compare_price >= price (nếu có)
   - Nếu compare_price < price → Raise `InvalidPriceException`

3. **SKU Uniqueness:**
   - SKU phải unique trong toàn hệ thống
   - Check: SELECT COUNT(*) FROM products WHERE sku = ?
   - Nếu tồn tại → Raise `DuplicateSKUException`

4. **Quantity Validation:**
   - quantity >= 0
   - Nếu quantity = 0 → Product status = "out_of_stock"

5. **Image Upload:**
   - Max 10 images/product
   - Allowed formats: jpg, jpeg, png, webp
   - Max size: 5MB/image
   - First image = primary image

6. **Category Validation:**
   - category_id phải tồn tại trong database
   - Query: SELECT id FROM categories WHERE id = ?

#### Processing Logic

```
1. Verify vendor authorization
   - Extract vendor_id from JWT token
   - Check is_verified = true
   - If not verified → Raise 403 "Tài khoản chưa được duyệt"
   ↓
2. Validate input data
   a) Price validation
      - If price <= 0 → Raise "Giá phải lớn hơn 0"
      - If compare_price exists AND compare_price < price → Raise error
   
   b) SKU uniqueness check
      - Query: SELECT COUNT(*) FROM products WHERE sku = ?
      - If exists → Raise "SKU đã tồn tại"
   
   c) Category validation
      - Query: SELECT id FROM categories WHERE id = category_id
      - If not found → Raise "Category không tồn tại"
   
   d) Quantity validation
      - If quantity < 0 → Raise "Số lượng không được âm"
   ↓
3. Generate product slug
   - From product name: "Áo thun nam cotton" → "ao-thun-nam-cotton"
   - Remove Vietnamese diacritics
   - Lowercase, replace spaces with hyphens
   - Ensure uniqueness (thêm suffix số nếu trùng)
   ↓
4. Upload images to MinIO
   a) Validate images
      - Check file type (jpg, png, webp)
      - Check file size <= 5MB
      - Max 10 images
   
   b) Upload each image
      - Generate unique filename: {uuid}.{extension}
      - Upload to MinIO bucket "products"
      - Get URL: http://minio:9000/products/{uuid}.jpg
   
   c) Store image URLs
      - images = [url1, url2, ...] (url1 = primary)
   ↓
5. Calculate discount percentage (nếu có compare_price)
   - discount_percent = ((compare_price - price) / compare_price) * 100
   - Round to 2 decimal places
   ↓
6. Create Product entity
   - id: UUID
   - vendor_id: từ JWT
   - name, slug, description
   - price, compare_price, discount_percent
   - sku, barcode (optional)
   - quantity, track_quantity: true
   - category_id
   - weight, dimensions
   - is_active: true
   - created_at: NOW()
   ↓
7. Save in transaction
   BEGIN TRANSACTION
   
   a) Insert product
      - INSERT INTO products (...)
      - Get product_id
   
   b) Insert images
      - For each image URL:
        INSERT INTO product_images (product_id, url, alt_text, position)
      - position: 0 (primary), 1, 2, ...
   
   COMMIT
   ↓
8. Emit ProductCreatedEvent
   - Routing key: "product.created"
   - Data: {product_id, vendor_id, name, price, sku}
   ↓
9. Clear product cache (Redis)
   - DEL products:list
   - DEL products:vendor:{vendor_id}
   ↓
10. Return response
```

#### Output
```typescript
{
  id: UUID
  vendor_id: UUID
  name: string
  slug: string
  description: string
  price: number
  compare_price?: number
  discount_percent?: number
  sku: string
  quantity: number
  is_active: boolean
  category: {
    id: UUID
    name: string
  }
  images: [
    {
      url: string
      alt_text: string
      position: number
    }
  ]
  created_at: datetime
}
```

#### Edge Cases

- **Vendor chưa verified:** 403 "Tài khoản chưa được duyệt. Không thể tạo sản phẩm."
- **Duplicate SKU:** 409 "SKU {sku} đã tồn tại trong hệ thống"
- **Invalid price:** 400 "Giá gốc phải lớn hơn hoặc bằng giá bán"
- **Image upload failed:** Rollback transaction, delete uploaded images, return 500
- **Category not found:** 404 "Category không tồn tại"

---

### 3.2 Cập Nhật Số Lượng Sản Phẩm (Update Inventory)

#### Input
```typescript
{
  product_id: UUID
  quantity: number      // Số lượng mới (có thể + hoặc -)
  operation: "set" | "increment" | "decrement"
}
```

#### Business Rules

1. **Authorization:**
   - Chỉ vendor owner của product mới được update
   - Check: product.vendor_id == current_user.id

2. **Quantity Operations:**
   - **set:** Đặt quantity = giá trị mới
   - **increment:** Tăng quantity lên (nhập hàng)
   - **decrement:** Giảm quantity xuống (bán hàng, hỏng hàng)

3. **Quantity Constraints:**
   - Quantity không được âm (>= 0)
   - Nếu operation = "decrement" và quantity hiện tại < giá trị giảm → Raise error

4. **Out of Stock Detection:**
   - Nếu quantity = 0 sau update → Emit ProductOutOfStockEvent

#### Processing Logic

```
1. Find product by ID
   - Query: SELECT * FROM products WHERE id = ? FOR UPDATE
   - If not found → Raise 404
   - FOR UPDATE: Lock row để tránh race condition
   ↓
2. Verify ownership
   - If product.vendor_id != current_user_id → Raise 403 "Bạn không có quyền sửa sản phẩm này"
   ↓
3. Calculate new quantity
   
   IF operation = "set":
     new_quantity = quantity
   
   IF operation = "increment":
     new_quantity = current_quantity + quantity
   
   IF operation = "decrement":
     new_quantity = current_quantity - quantity
     IF new_quantity < 0:
       Raise "Số lượng không đủ. Hiện tại: {current_quantity}"
   ↓
4. Update quantity
   - UPDATE products SET quantity = new_quantity, updated_at = NOW()
     WHERE id = product_id
   ↓
5. Check out of stock
   IF new_quantity = 0:
     a) Emit ProductOutOfStockEvent
        - Routing key: "product.stock.out"
        - Data: {product_id, vendor_id, product_name}
     b) Send notification to vendor
        - Email: "Sản phẩm {name} đã hết hàng"
   ↓
6. Log inventory change
   - INSERT INTO inventory_logs (product_id, operation, quantity_change, old_quantity, new_quantity, user_id, created_at)
   ↓
7. Clear cache
   - DEL products:detail:{product_id}
   ↓
8. Return response
```

#### Output
```typescript
{
  product_id: UUID
  old_quantity: number
  new_quantity: number
  operation: string
  message: string
}
```

---

## 4. Cart Management

### 4.1 Thêm Sản Phẩm Vào Giỏ Hàng (Add to Cart)

> **Note:** Cart được quản lý ở **Frontend (Redux state)**, KHÔNG có Cart API. Logic này chỉ ở Redux reducer.

#### Input (Redux Action Payload)
```typescript
{
  product_id: UUID
  name: string
  price: number
  quantity: number    // Số lượng muốn thêm
  image?: string
  vendor_id: UUID
  vendor_name: string
}
```

#### Business Rules (Frontend Logic)

1. **Duplicate Product Check:**
   - Nếu product_id đã có trong cart → Tăng quantity
   - Nếu chưa có → Thêm item mới

2. **Quantity Limits:**
   - Min quantity per item: 1
   - Max quantity per item: 99 (prevent abuse)
   - Không check với inventory ở bước này (check khi checkout)

3. **Cart Size Limit:**
   - Max 100 items trong cart (tổng unique products)

#### Processing Logic (Redux Reducer)

```typescript
// store/slices/cartSlice.ts

case 'cart/addItem':
  const existingItem = state.items.find(item => item.product_id === action.payload.product_id)
  
  if (existingItem) {
    // Sản phẩm đã có trong cart → Tăng quantity
    const newQuantity = existingItem.quantity + action.payload.quantity
    
    if (newQuantity > 99) {
      // Max quantity per item
      throw new Error("Số lượng tối đa cho 1 sản phẩm là 99")
    }
    
    existingItem.quantity = newQuantity
  } else {
    // Sản phẩm mới → Thêm vào cart
    if (state.items.length >= 100) {
      throw new Error("Giỏ hàng đã đầy (tối đa 100 sản phẩm)")
    }
    
    state.items.push({
      product_id: action.payload.product_id,
      name: action.payload.name,
      price: action.payload.price,
      quantity: action.payload.quantity,
      image: action.payload.image,
      vendor_id: action.payload.vendor_id,
      vendor_name: action.payload.vendor_name
    })
  }
  
  // Redux Persist sẽ tự động lưu vào localStorage
```

#### UI Feedback

- Toast notification: "Đã thêm {product_name} vào giỏ hàng"
- Cart icon badge: Hiển thị tổng số items
- Cart drawer: Có thể mở để xem nhanh

---

### 4.2 Tính Tổng Giỏ Hàng (Calculate Cart Total)

#### Business Rules

1. **Subtotal Calculation:**
   - Subtotal = Σ (item.price × item.quantity)

2. **Grouping by Vendor:**
   - Cart items được nhóm theo vendor_id
   - Hiển thị subtotal cho mỗi vendor

#### Processing Logic (Redux Selector)

```typescript
// store/slices/cartSlice.ts

export const selectCartTotalPrice = (state: RootState) => {
  return state.cart.items.reduce((total, item) => {
    return total + (item.price * item.quantity)
  }, 0)
}

export const selectCartTotalItems = (state: RootState) => {
  return state.cart.items.reduce((total, item) => {
    return total + item.quantity
  }, 0)
}

export const selectCartGroupedByVendor = (state: RootState) => {
  const grouped: Record<string, CartItem[]> = {}
  
  state.cart.items.forEach(item => {
    if (!grouped[item.vendor_id]) {
      grouped[item.vendor_id] = []
    }
    grouped[item.vendor_id].push(item)
  })
  
  return Object.entries(grouped).map(([vendor_id, items]) => ({
    vendor_id,
    vendor_name: items[0].vendor_name,
    items,
    subtotal: items.reduce((sum, item) => sum + (item.price * item.quantity), 0)
  }))
}
```

---

## 5. Order Processing

### 5.1 Tạo Đơn Hàng (Create Order)

#### Input
```typescript
{
  items: [
    {
      product_id: UUID
      quantity: number
    }
  ]
  shipping_address: {
    full_name: string
    phone: string
    address_line1: string
    address_line2?: string
    city: string
    district: string
    ward: string
    postal_code?: string
  }
  payment_method: "cod" | "card" | "bank_transfer"
  notes?: string
}
```

#### Business Rules

1. **Customer Authentication:**
   - Phải đăng nhập (JWT token required)
   - Extract customer_id từ token

2. **Product Validation:**
   - Tất cả product_ids phải tồn tại
   - Products phải is_active = true
   - Vendors phải is_verified = true

3. **Inventory Check:**
   - Mỗi product phải có quantity >= order_quantity
   - Nếu không đủ → Raise `InsufficientStockException`

4. **Price Snapshot:**
   - Lưu giá tại thời điểm đặt hàng (không dùng giá hiện tại)
   - Giá có thể thay đổi sau, nhưng order giữ nguyên giá cũ

5. **Order Number Generation:**
   - Format: ORD-{date}-{sequence}
   - Example: ORD-20240115-001
   - Unique constraint

6. **Multi-Vendor Order Handling:**
   - 1 order có thể chứa sản phẩm từ nhiều vendors
   - Mỗi order_item lưu vendor_id
   - Mỗi vendor quản lý items của mình độc lập

#### Processing Logic

```
1. Authenticate customer
   - Extract customer_id from JWT token
   - Verify token valid, not expired
   ↓
2. Validate shipping address
   - Check required fields: full_name, phone, address_line1, city
   - Validate phone format
   ↓
3. Get product details & validate
   FOR EACH item in items:
     a) Call Product Service: GET /products/{product_id}
        - If not found → Raise 404 "Sản phẩm {id} không tồn tại"
        - If is_active = false → Raise 400 "Sản phẩm {name} không còn bán"
     
     b) Get vendor info
        - Get vendor_id from product
        - Call User Service: GET /users/{vendor_id}
        - If is_verified = false → Raise 400 "Vendor {name} chưa được xác thực"
     
     c) Check inventory
        - If product.quantity < item.quantity:
          Raise 400 "Sản phẩm {name} chỉ còn {quantity} trong kho"
     
     d) Store product details (snapshot)
        - product_name: product.name (snapshot)
        - product_sku: product.sku (snapshot)
        - unit_price: product.price (snapshot - giá tại thời điểm đặt)
        - vendor_id: product.vendor_id
   ↓
4. Calculate order totals
   a) Subtotal
      - subtotal = Σ (unit_price × quantity)
   
   b) Tax (VAT 10%)
      - tax_amount = subtotal × 0.1
   
   c) Shipping fee
      - Logic:
        IF subtotal >= 500000:  // Free ship nếu >= 500k
          shipping_amount = 0
        ELSE:
          shipping_amount = 30000  // Phí ship cố định 30k
   
   d) Discount (nếu có voucher - future)
      - discount_amount = 0  // Placeholder
   
   e) Total
      - total_amount = subtotal + tax_amount + shipping_amount - discount_amount
   ↓
5. Generate order number
   - Get current date: YYYYMMDD
   - Get sequence number for today:
     SELECT COUNT(*) FROM orders WHERE DATE(created_at) = CURRENT_DATE
   - Format: ORD-{date}-{sequence+1:03d}
   - Example: ORD-20240115-001
   ↓
6. Create Order entity
   - id: UUID
   - customer_id: từ JWT
   - order_number: từ step 5
   - status: "pending"
   - subtotal, tax_amount, shipping_amount, discount_amount, total_amount
   - payment_method, payment_status: "pending"
   - shipping_address: JSON
   - billing_address: Same as shipping (hoặc riêng nếu có)
   - notes
   - created_at: NOW()
   ↓
7. Create OrderItems
   FOR EACH item:
     - id: UUID
     - order_id: từ step 6
     - product_id
     - vendor_id
     - product_name (snapshot)
     - product_sku (snapshot)
     - quantity
     - unit_price (snapshot)
     - total_price: unit_price × quantity
   ↓
8. Save in database transaction
   BEGIN TRANSACTION
   
   a) Insert order
      INSERT INTO orders (...)
   
   b) Insert order items
      FOR EACH item:
        INSERT INTO order_items (...)
   
   c) Update product inventory
      FOR EACH item:
        UPDATE products 
        SET quantity = quantity - item.quantity
        WHERE id = item.product_id AND quantity >= item.quantity
        
        IF affected_rows = 0:
          ROLLBACK
          Raise "Sản phẩm {name} không đủ hàng (có thể đã bán hết)"
   
   COMMIT
   ↓
9. Emit OrderCreatedEvent
   - Routing key: "order.created"
   - Event data:
     {
       order_id, order_number,
       customer_id, customer_email,
       total_amount,
       items: [
         {product_id, vendor_id, product_name, quantity, unit_price}
       ]
     }
   - Publish to RabbitMQ
   ↓
10. Clear cart (Frontend sau khi nhận response)
    - Redux action: clearCart()
    ↓
11. Return response
```

#### Output
```typescript
{
  id: UUID
  order_number: string      // "ORD-20240115-001"
  status: "pending"
  subtotal: number
  tax_amount: number
  shipping_amount: number
  discount_amount: number
  total_amount: number
  payment_method: string
  payment_status: "pending"
  items: [
    {
      product_id: UUID
      product_name: string
      product_sku: string
      quantity: number
      unit_price: number
      total_price: number
      vendor_id: UUID
    }
  ]
  shipping_address: {...}
  created_at: datetime
}
```

#### Edge Cases

- **Product hết hàng:** "Sản phẩm {name} đã hết hàng. Vui lòng xóa khỏi giỏ hàng."
- **Product không active:** "Sản phẩm {name} không còn bán."
- **Vendor chưa verified:** "Không thể đặt hàng từ vendor chưa được xác thực."
- **Race condition (nhiều người đặt cùng lúc):**
  - Sử dụng `FOR UPDATE` lock khi update inventory
  - Nếu không đủ hàng → Rollback transaction
  - Return 409 Conflict "Sản phẩm vừa hết hàng"
- **Database error:** Rollback toàn bộ transaction, không tạo order

---

### 5.2 Cập Nhật Trạng Thái Đơn Hàng (Update Order Status)

#### Input
```typescript
{
  order_id: UUID
  new_status: "confirmed" | "processing" | "shipped" | "delivered" | "cancelled"
  tracking_number?: string  // Required nếu status = "shipped"
  cancel_reason?: string    // Required nếu status = "cancelled"
}
```

#### Business Rules

1. **Authorization:**
   - Vendor chỉ update được orders chứa sản phẩm của mình
   - Admin có thể update bất kỳ order nào
   - Customer chỉ có thể cancel (nếu status = "pending")

2. **Valid Status Transitions:**
   ```
   pending → confirmed, cancelled
   confirmed → processing, cancelled
   processing → shipped, cancelled
   shipped → delivered
   delivered → (final, không thể thay đổi)
   cancelled → (final, không thể thay đổi)
   ```

3. **Tracking Number:**
   - Required khi chuyển sang "shipped"
   - Format: Alphanumeric, 8-20 ký tự

4. **Inventory Rollback:**
   - Nếu cancel order → Hoàn lại inventory cho products
   - Chỉ rollback khi status = "pending" hoặc "confirmed"

#### Processing Logic

```
1. Find order by ID
   - Query: SELECT * FROM orders WHERE id = ? FOR UPDATE
   - Include order_items
   - If not found → Raise 404
   ↓
2. Verify authorization
   
   IF user_role = "customer":
     - Check order.customer_id = current_user_id
     - Only allow: pending → cancelled
     - Raise 403 nếu không match
   
   IF user_role = "vendor":
     - Check order có chứa sản phẩm của vendor
     - Query: SELECT COUNT(*) FROM order_items 
              WHERE order_id = ? AND vendor_id = ?
     - If count = 0 → Raise 403 "Bạn không có sản phẩm trong đơn hàng này"
   
   IF user_role = "admin":
     - Allow all actions
   ↓
3. Validate status transition
   - Check current_status → new_status có hợp lệ không
   
   allowed_transitions = {
     "pending": ["confirmed", "cancelled"],
     "confirmed": ["processing", "cancelled"],
     "processing": ["shipped", "cancelled"],
     "shipped": ["delivered"],
     "delivered": [],  // Final status
     "cancelled": []   // Final status
   }
   
   IF new_status NOT IN allowed_transitions[current_status]:
     Raise 400 "Không thể chuyển từ {current_status} sang {new_status}"
   ↓
4. Validate required fields
   
   IF new_status = "shipped":
     IF tracking_number is None:
       Raise 400 "Mã vận đơn là bắt buộc khi chuyển sang trạng thái 'shipped'"
     Validate tracking_number format
   
   IF new_status = "cancelled":
     IF cancel_reason is None:
       Raise 400 "Lý do hủy là bắt buộc"
   ↓
5. Update order status
   
   BEGIN TRANSACTION
   
   a) Update order
      UPDATE orders 
      SET status = new_status,
          tracking_number = ? (if shipped),
          updated_at = NOW()
      WHERE id = order_id
   
   b) IF new_status = "cancelled" AND current_status IN ["pending", "confirmed"]:
      // Rollback inventory
      FOR EACH item in order_items:
        UPDATE products
        SET quantity = quantity + item.quantity
        WHERE id = item.product_id
      
      Log cancel reason:
        INSERT INTO order_cancellation_log (order_id, reason, cancelled_by, created_at)
   
   COMMIT
   ↓
6. Emit status change event
   
   IF new_status = "confirmed":
     Emit OrderConfirmedEvent
     - Routing key: "order.confirmed"
   
   IF new_status = "shipped":
     Emit OrderShippedEvent
     - Routing key: "order.shipped"
     - Data: {order_id, tracking_number, customer_email}
   
   IF new_status = "delivered":
     Emit OrderDeliveredEvent
     - Routing key: "order.delivered"
   
   IF new_status = "cancelled":
     Emit OrderCancelledEvent
     - Routing key: "order.cancelled"
     - Data: {order_id, cancel_reason}
   ↓
7. Send notification
   - Notification Service sẽ consume event và gửi email
   ↓
8. Clear order cache
   - DEL orders:detail:{order_id}
   - DEL orders:customer:{customer_id}
   ↓
9. Return response
```

#### Output
```typescript
{
  order_id: UUID
  order_number: string
  old_status: string
  new_status: string
  tracking_number?: string
  updated_at: datetime
  message: string
}
```

---

## 6. Notification System

### 6.1 Gửi Email Xác Nhận Đơn Hàng (Order Confirmation Email)

#### Trigger
- Event: `OrderCreatedEvent` từ RabbitMQ
- Routing key: `order.created`

#### Event Data
```typescript
{
  order_id: UUID
  order_number: string
  customer_id: UUID
  customer_email: string
  customer_name: string
  total_amount: number
  items: [
    {
      product_id: UUID
      product_name: string
      quantity: number
      unit_price: number
      vendor_name: string
    }
  ]
}
```

#### Business Rules

1. **Email Template:**
   - Subject: "Xác nhận đơn hàng #{order_number}"
   - Template file: `order_confirmation.html`

2. **Email Content:**
   - Cảm ơn customer
   - Order number
   - Danh sách sản phẩm (nhóm theo vendor)
   - Subtotal mỗi vendor
   - Tổng tiền
   - Địa chỉ giao hàng
   - Link tracking: `https://domain.com/orders/{order_id}`

#### Processing Logic

```
1. Consume OrderCreatedEvent from RabbitMQ
   - Queue: notification.queue
   - Routing key: order.created
   ↓
2. Parse event data
   - Extract: order_id, order_number, customer_email, items, total_amount
   ↓
3. Get full order details (nếu event không đủ thông tin)
   - Call Order Service: GET /orders/{order_id}
   - Get shipping address
   ↓
4. Group items by vendor
   - Group items theo vendor_id
   - Calculate subtotal cho mỗi vendor
   ↓
5. Render email template
   - Template: order_confirmation.html
   - Data:
     {
       customer_name,
       order_number,
       order_date: NOW(),
       vendors: [
         {
           vendor_name,
           items: [{product_name, quantity, unit_price, total}],
           subtotal
         }
       ],
       subtotal,
       tax_amount,
       shipping_amount,
       total_amount,
       shipping_address,
       tracking_url: "https://domain.com/orders/{order_id}"
     }
   ↓
6. Send email via SMTP
   - To: customer_email
   - From: "noreply@ecommerce.com"
   - Subject: "Xác nhận đơn hàng #{order_number}"
   - Body: Rendered HTML template
   - Retry: Max 3 lần nếu failed
   ↓
7. Log notification
   - INSERT INTO notification_log (type, recipient, order_id, status, sent_at)
   ↓
8. Acknowledge message
   - RabbitMQ: ACK message (remove from queue)
   - If error: NACK message (requeue for retry)
```

#### Email Template Example

```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>Xác nhận đơn hàng</title>
</head>
<body>
  <h1>Cảm ơn bạn đã đặt hàng!</h1>
  
  <p>Xin chào {{customer_name}},</p>
  
  <p>Chúng tôi đã nhận được đơn hàng <strong>#{{order_number}}</strong> của bạn.</p>
  
  <h2>Chi tiết đơn hàng:</h2>
  
  {{#each vendors}}
  <h3>{{vendor_name}}</h3>
  <table>
    <tr>
      <th>Sản phẩm</th>
      <th>Số lượng</th>
      <th>Đơn giá</th>
      <th>Thành tiền</th>
    </tr>
    {{#each items}}
    <tr>
      <td>{{product_name}}</td>
      <td>{{quantity}}</td>
      <td>{{unit_price}}</td>
      <td>{{total}}</td>
    </tr>
    {{/each}}
  </table>
  <p><strong>Tổng: {{subtotal}}</strong></p>
  {{/each}}
  
  <hr>
  
  <table>
    <tr>
      <td>Tổng phụ:</td>
      <td>{{subtotal}}</td>
    </tr>
    <tr>
      <td>Thuế VAT (10%):</td>
      <td>{{tax_amount}}</td>
    </tr>
    <tr>
      <td>Phí vận chuyển:</td>
      <td>{{shipping_amount}}</td>
    </tr>
    <tr>
      <td><strong>TỔNG CỘNG:</strong></td>
      <td><strong>{{total_amount}}</strong></td>
    </tr>
  </table>
  
  <h3>Địa chỉ giao hàng:</h3>
  <p>
    {{shipping_address.full_name}}<br>
    {{shipping_address.phone}}<br>
    {{shipping_address.address_line1}}<br>
    {{shipping_address.city}}
  </p>
  
  <p>
    <a href="{{tracking_url}}">Theo dõi đơn hàng</a>
  </p>
  
  <p>Trân trọng,<br>Đội ngũ E-commerce</p>
</body>
</html>
```

---

## 7. Inventory Management

### 7.1 Kiểm Tra Tồn Kho Trước Khi Đặt Hàng

#### Business Rules

1. **Real-time Check:**
   - Check tại thời điểm tạo order (không check khi add to cart)
   - Sử dụng `SELECT ... FOR UPDATE` để lock row

2. **Atomic Operation:**
   - Check inventory VÀ update quantity trong cùng 1 transaction
   - Tránh race condition (2 orders đặt cùng lúc)

#### Processing Logic

```sql
BEGIN TRANSACTION;

-- Lock product row
SELECT id, name, quantity 
FROM products 
WHERE id = 'product-uuid' 
FOR UPDATE;

-- Check quantity
IF quantity >= order_quantity:
  -- Update inventory
  UPDATE products 
  SET quantity = quantity - order_quantity,
      updated_at = NOW()
  WHERE id = 'product-uuid';
  
  COMMIT;
ELSE:
  ROLLBACK;
  RAISE EXCEPTION 'Insufficient stock';
```

---

### 7.2 Cảnh Báo Sắp Hết Hàng (Low Stock Alert)

#### Business Rules

1. **Threshold:**
   - Low stock khi quantity <= 10
   - Critical stock khi quantity <= 3

2. **Notification:**
   - Gửi email cho vendor
   - Hiển thị warning trên dashboard

#### Processing Logic

```
AFTER product inventory update:
  
  IF new_quantity <= 10 AND new_quantity > 3:
    a) Emit LowStockEvent
       - Routing key: "product.stock.low"
       - Data: {product_id, product_name, vendor_id, quantity}
    
    b) Send email to vendor
       - Subject: "Cảnh báo: Sản phẩm {name} sắp hết hàng"
       - Body: "Sản phẩm {name} chỉ còn {quantity} trong kho. Vui lòng nhập thêm hàng."
  
  IF new_quantity <= 3:
    a) Emit CriticalStockEvent
       - Priority: HIGH
    
    b) Send urgent email
       - Subject: "KHẨN CẤP: Sản phẩm {name} sắp hết"
  
  IF new_quantity = 0:
    a) Emit OutOfStockEvent
    b) Update product status
    c) Hide from public listing (is_active = false temporarily)
```

---

## 8. Payment Processing

### 8.1 Cash on Delivery (COD)

#### Business Rules

1. **Default Payment Method:**
   - COD là phương thức mặc định
   - payment_status = "pending" khi tạo order

2. **Payment Confirmation:**
   - Vendor xác nhận đã nhận tiền
   - Update payment_status = "paid"
   - Chỉ update khi order_status = "delivered"

#### Processing Logic

```
WHEN vendor confirms payment received:

1. Check order status
   - IF status != "delivered":
     Raise "Chỉ có thể xác nhận thanh toán khi đơn hàng đã giao"
   ↓
2. Update payment status
   - UPDATE orders 
     SET payment_status = "paid", payment_confirmed_at = NOW()
     WHERE id = order_id
   ↓
3. Emit PaymentCompletedEvent
   - Routing key: "payment.completed"
   ↓
4. Calculate vendor earnings
   - earnings = order_items_total (của vendor đó)
   - Commission: Platform lấy 10% (optional)
   - vendor_earnings = earnings * 0.9
   ↓
5. Record transaction
   - INSERT INTO transactions (order_id, vendor_id, amount, commission, net_amount, status)
```

---

### 8.2 Online Payment (Future - Stripe/PayPal)

> **Note:** Đây là placeholder cho future implementation

#### Business Rules

1. **Payment Gateway Integration:**
   - Stripe hoặc PayPal API
   - Payment intent tạo trước khi checkout

2. **Webhook Handling:**
   - Nhận webhook từ payment gateway
   - Verify signature
   - Update order payment_status

#### Processing Logic (Placeholder)

```
1. Create payment intent
   - Amount: order.total_amount
   - Currency: VND
   - Metadata: {order_id, customer_id}
   ↓
2. Return client_secret to frontend
   ↓
3. Frontend handles payment UI (Stripe Elements)
   ↓
4. Receive webhook from Stripe
   - Event: payment_intent.succeeded
   - Verify webhook signature
   ↓
5. Update order
   - payment_status = "paid"
   - payment_method = "card"
   - Emit PaymentCompletedEvent
```

---

## 🎯 Tổng Kết Logic Nghiệp Vụ

File này đã cover:

✅ **User & Vendor Management**
- Đăng ký, đăng nhập với validation chi tiết
- Vendor approval workflow
- Role-based authorization

✅ **Product Management**
- Tạo sản phẩm với image upload
- Inventory management với concurrency control
- Low stock alerts

✅ **Cart & Checkout**
- Frontend cart logic (Redux)
- Multi-vendor cart grouping

✅ **Order Processing**
- Order creation với validation đầy đủ
- Price snapshot logic
- Multi-vendor order handling
- Status transitions với business rules
- Inventory management atomic operations

✅ **Notifications**
- Event-driven email system
- Email templates

✅ **Payment**
- COD workflow
- Future online payment placeholder

---

**Tiếp theo:** Đọc file `02-architecture.md` để hiểu kiến trúc hệ thống chi tiết.

