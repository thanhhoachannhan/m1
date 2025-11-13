# 🎨 Frontend Implementation - Next.js + Redux

> **Mục đích:** Hướng dẫn chi tiết implement frontend với Next.js, Redux Toolkit, và Shadcn/UI.

---

## 📂 Project Structure

```
apps/web/
├── src/
│   ├── app/
│   │   ├── (auth)/              # Auth routes
│   │   │   ├── login/
│   │   │   │   └── page.tsx
│   │   │   ├── register/
│   │   │   │   └── page.tsx
│   │   │   └── layout.tsx
│   │   ├── (shop)/              # Shop routes (public)
│   │   │   ├── page.tsx         # Homepage
│   │   │   ├── products/
│   │   │   │   ├── page.tsx     # Product listing
│   │   │   │   └── [slug]/
│   │   │   │       └── page.tsx # Product detail
│   │   │   ├── cart/
│   │   │   │   └── page.tsx
│   │   │   ├── checkout/
│   │   │   │   └── page.tsx
│   │   │   └── layout.tsx
│   │   ├── (dashboard)/         # Dashboard (protected)
│   │   │   ├── dashboard/
│   │   │   │   └── page.tsx
│   │   │   ├── products/        # Vendor: manage products
│   │   │   │   ├── page.tsx
│   │   │   │   ├── new/
│   │   │   │   │   └── page.tsx
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx
│   │   │   ├── orders/          # View orders
│   │   │   │   ├── page.tsx
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx
│   │   │   └── layout.tsx
│   │   ├── layout.tsx           # Root layout
│   │   └── globals.css
│   ├── components/
│   │   ├── ui/                  # Shadcn components
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── input.tsx
│   │   │   └── ...
│   │   ├── auth/
│   │   │   ├── login-form.tsx
│   │   │   └── register-form.tsx
│   │   ├── products/
│   │   │   ├── product-card.tsx
│   │   │   ├── product-list.tsx
│   │   │   └── product-filters.tsx
│   │   ├── orders/
│   │   │   ├── order-card.tsx
│   │   │   └── order-timeline.tsx
│   │   └── layout/
│   │       ├── header.tsx
│   │       ├── sidebar.tsx
│   │       └── footer.tsx
│   ├── lib/
│   │   ├── api/                 # API clients
│   │   │   ├── client.ts        # Axios instance
│   │   │   ├── auth.ts
│   │   │   ├── products.ts
│   │   │   └── orders.ts
│   │   ├── hooks/               # Custom hooks
│   │   │   ├── use-auth.ts
│   │   │   ├── use-cart.ts
│   │   │   └── use-toast.ts
│   │   ├── utils.ts
│   │   └── validations.ts       # Zod schemas
│   ├── store/
│   │   ├── index.ts             # Store config
│   │   └── slices/
│   │       ├── authSlice.ts
│   │       └── cartSlice.ts
│   └── types/
│       ├── api.ts
│       └── models.ts
├── public/
├── .env.local
├── next.config.js
├── tailwind.config.ts
├── components.json              # Shadcn config
└── package.json
```

---

## 🔧 Setup Instructions

### 1. Create Next.js App

```bash
npx create-next-app@latest apps/web --typescript --tailwind --app --no-src-dir
cd apps/web
```

### 2. Install Dependencies

```bash
# Shadcn/UI
npx shadcn-ui@latest init

# Redux
npm install @reduxjs/toolkit react-redux redux-persist

# Form & Validation
npm install react-hook-form @hookform/resolvers zod

# HTTP Client
npm install axios

# Utilities
npm install date-fns clsx tailwind-merge lucide-react
```

### 3. Install Shadcn Components

```bash
npx shadcn-ui@latest add button
npx shadcn-ui@latest add card
npx shadcn-ui@latest add input
npx shadcn-ui@latest add form
npx shadcn-ui@latest add dialog
npx shadcn-ui@latest add toast
npx shadcn-ui@latest add dropdown-menu
npx shadcn-ui@latest add avatar
npx shadcn-ui@latest add badge
npx shadcn-ui@latest add table
```

---

## 📝 Implementation Details

### Redux Store Setup

**`store/index.ts`:**
```typescript
import { configureStore } from '@reduxjs/toolkit'
import { persistStore, persistReducer, FLUSH, REHYDRATE, PAUSE, PERSIST, PURGE, REGISTER } from 'redux-persist'
import storage from 'redux-persist/lib/storage'
import authReducer from './slices/authSlice'
import cartReducer from './slices/cartSlice'

// Persist configs
const authPersistConfig = {
  key: 'auth',
  storage,
  whitelist: ['user', 'token', 'refreshToken']
}

const cartPersistConfig = {
  key: 'cart',
  storage,
  whitelist: ['items']
}

const persistedAuthReducer = persistReducer(authPersistConfig, authReducer)
const persistedCartReducer = persistReducer(cartPersistConfig, cartReducer)

export const store = configureStore({
  reducer: {
    auth: persistedAuthReducer,
    cart: persistedCartReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: [FLUSH, REHYDRATE, PAUSE, PERSIST, PURGE, REGISTER],
      },
    }),
})

export const persistor = persistStore(store)

// Types
export type RootState = ReturnType<typeof store.getState>
export type AppDispatch = typeof store.dispatch

// Typed hooks
import { useDispatch, useSelector } from 'react-redux'
export const useAppDispatch = useDispatch.withTypes<AppDispatch>()
export const useAppSelector = useSelector.withTypes<RootState>()
```

---

### Auth Slice

**`store/slices/authSlice.ts`:**
```typescript
import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { authApi } from '@/lib/api/auth'

interface User {
  id: string
  email: string
  username: string
  role: string
}

interface AuthState {
  user: User | null
  token: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  isLoading: boolean
  error: string | null
}

const initialState: AuthState = {
  user: null,
  token: null,
  refreshToken: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,
}

// Async thunks
export const login = createAsyncThunk(
  'auth/login',
  async (credentials: { username: string; password: string }) => {
    const response = await authApi.login(credentials)
    return response.data
  }
)

export const fetchCurrentUser = createAsyncThunk(
  'auth/fetchCurrentUser',
  async () => {
    const response = await authApi.getCurrentUser()
    return response.data
  }
)

export const logout = createAsyncThunk('auth/logout', async () => {
  await authApi.logout()
})

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    setToken: (state, action) => {
      state.token = action.payload
    },
    clearAuth: (state) => {
      state.user = null
      state.token = null
      state.refreshToken = null
      state.isAuthenticated = false
    },
  },
  extraReducers: (builder) => {
    builder
      // Login
      .addCase(login.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(login.fulfilled, (state, action) => {
        state.isLoading = false
        state.token = action.payload.access_token
        state.refreshToken = action.payload.refresh_token
        state.isAuthenticated = true
      })
      .addCase(login.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.error.message || 'Login failed'
      })
      // Fetch user
      .addCase(fetchCurrentUser.fulfilled, (state, action) => {
        state.user = action.payload
      })
      // Logout
      .addCase(logout.fulfilled, (state) => {
        state.user = null
        state.token = null
        state.refreshToken = null
        state.isAuthenticated = false
      })
  },
})

export const { setToken, clearAuth } = authSlice.actions
export default authSlice.reducer

// Selectors
export const selectAuth = (state: RootState) => state.auth
export const selectIsAuthenticated = (state: RootState) => state.auth.isAuthenticated
export const selectUser = (state: RootState) => state.auth.user
export const selectToken = (state: RootState) => state.auth.token
```

---

### Cart Slice

**`store/slices/cartSlice.ts`:**
```typescript
import { createSlice, PayloadAction } from '@reduxjs/toolkit'

interface CartItem {
  product_id: string
  name: string
  price: number
  quantity: number
  image?: string
  vendor_id: string
  vendor_name: string
}

interface CartState {
  items: CartItem[]
}

const initialState: CartState = {
  items: [],
}

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    addItem: (state, action: PayloadAction<CartItem>) => {
      const existingItem = state.items.find(
        (item) => item.product_id === action.payload.product_id
      )
      
      if (existingItem) {
        existingItem.quantity += action.payload.quantity
      } else {
        state.items.push(action.payload)
      }
    },
    removeItem: (state, action: PayloadAction<string>) => {
      state.items = state.items.filter(
        (item) => item.product_id !== action.payload
      )
    },
    updateQuantity: (state, action: PayloadAction<{ product_id: string; quantity: number }>) => {
      const item = state.items.find((item) => item.product_id === action.payload.product_id)
      if (item) {
        if (action.payload.quantity <= 0) {
          state.items = state.items.filter((i) => i.product_id !== action.payload.product_id)
        } else {
          item.quantity = action.payload.quantity
        }
      }
    },
    clearCart: (state) => {
      state.items = []
    },
  },
})

export const { addItem, removeItem, updateQuantity, clearCart } = cartSlice.actions
export default cartSlice.reducer

// Selectors
export const selectCartItems = (state: RootState) => state.cart.items
export const selectCartTotalPrice = (state: RootState) =>
  state.cart.items.reduce((total, item) => total + item.price * item.quantity, 0)
export const selectCartTotalItems = (state: RootState) =>
  state.cart.items.reduce((total, item) => total + item.quantity, 0)
```

---

### API Client

**`lib/api/client.ts`:**
```typescript
import axios from 'axios'
import { store } from '@/store'
import { setToken, clearAuth } from '@/store/slices/authSlice'

const apiClient = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    const token = store.getState().auth.token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      
      try {
        const refreshToken = store.getState().auth.refreshToken
        if (!refreshToken) throw new Error('No refresh token')
        
        const { data } = await axios.post(
          `${process.env.NEXT_PUBLIC_API_URL}/auth/refresh`,
          { refresh_token: refreshToken }
        )
        
        store.dispatch(setToken(data.access_token))
        originalRequest.headers.Authorization = `Bearer ${data.access_token}`
        
        return apiClient(originalRequest)
      } catch (refreshError) {
        store.dispatch(clearAuth())
        window.location.href = '/login'
        return Promise.reject(refreshError)
      }
    }
    
    return Promise.reject(error)
  }
)

export default apiClient
```

---

### Component Examples

**`components/products/product-card.tsx`:**
```typescript
import { Card, CardContent, CardFooter } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { ShoppingCart } from 'lucide-react'
import Image from 'next/image'
import Link from 'next/link'
import { useAppDispatch } from '@/store'
import { addItem } from '@/store/slices/cartSlice'
import { useToast } from '@/lib/hooks/use-toast'

interface ProductCardProps {
  product: {
    id: string
    name: string
    slug: string
    price: number
    compare_price?: number
    image: string
    vendor_id: string
    vendor_name: string
  }
}

export function ProductCard({ product }: ProductCardProps) {
  const dispatch = useAppDispatch()
  const { toast } = useToast()
  
  const discount = product.compare_price
    ? Math.round(((product.compare_price - product.price) / product.compare_price) * 100)
    : null
  
  const handleAddToCart = () => {
    dispatch(addItem({
      product_id: product.id,
      name: product.name,
      price: product.price,
      quantity: 1,
      image: product.image,
      vendor_id: product.vendor_id,
      vendor_name: product.vendor_name,
    }))
    
    toast({
      title: "Đã thêm vào giỏ hàng",
      description: product.name,
    })
  }
  
  return (
    <Card className="overflow-hidden hover:shadow-lg transition-shadow">
      <Link href={`/products/${product.slug}`}>
        <div className="relative aspect-square">
          <Image
            src={product.image}
            alt={product.name}
            fill
            className="object-cover"
          />
          {discount && (
            <Badge className="absolute top-2 right-2" variant="destructive">
              -{discount}%
            </Badge>
          )}
        </div>
      </Link>
      
      <CardContent className="p-4">
        <Link href={`/products/${product.slug}`}>
          <h3 className="font-semibold line-clamp-2 hover:text-primary">
            {product.name}
          </h3>
        </Link>
        
        <div className="mt-2 flex items-baseline gap-2">
          <span className="text-2xl font-bold">
            {product.price.toLocaleString('vi-VN')} ₫
          </span>
          {product.compare_price && (
            <span className="text-sm text-muted-foreground line-through">
              {product.compare_price.toLocaleString('vi-VN')} ₫
            </span>
          )}
        </div>
        
        <p className="text-sm text-muted-foreground mt-1">
          {product.vendor_name}
        </p>
      </CardContent>
      
      <CardFooter className="p-4 pt-0">
        <Button onClick={handleAddToCart} className="w-full">
          <ShoppingCart className="w-4 h-4 mr-2" />
          Thêm vào giỏ
        </Button>
      </CardFooter>
    </Card>
  )
}
```

---

## 📋 Key Features

### Authentication Flow
1. User fills login form
2. Dispatch `login()` thunk
3. Store tokens in Redux
4. Redux Persist saves to localStorage
5. Axios interceptor adds token to requests
6. Auto-refresh token on 401

### Cart Flow
1. User clicks "Add to cart"
2. Dispatch `addItem()` action
3. Redux updates cart state
4. Redux Persist saves to localStorage
5. Cart icon shows item count
6. Navigate to `/checkout` to create order

### Protected Routes
```typescript
// middleware.ts
import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

export function middleware(request: NextRequest) {
  const token = request.cookies.get('token')
  
  if (!token && request.nextUrl.pathname.startsWith('/dashboard')) {
    return NextResponse.redirect(new URL('/login', request.url))
  }
  
  return NextResponse.next()
}

export const config = {
  matcher: '/dashboard/:path*',
}
```

---

**Tiếp theo:** Đọc `08-gateway.md` và `09-testing.md`.

