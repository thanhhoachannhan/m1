# 🎨 E-commerce Frontend

Next.js 14 + TypeScript + Redux Toolkit + Shadcn/UI + Tailwind CSS

## 📋 Features

- ✅ Next.js 14 (App Router)
- ✅ TypeScript 5+
- ✅ Redux Toolkit (State Management)
- ✅ Shadcn/UI Components
- ✅ Tailwind CSS
- ✅ Axios with interceptors
- ✅ JWT Authentication
- ✅ Shopping Cart

## 🚀 Quick Start

### 1. Start Frontend
```bash
bash run.sh
```

### 2. Stop Frontend
```bash
bash stop.sh
```

### 3. Development Mode
```bash
npm run dev
```

## 🌐 URLs

| Page | URL |
|------|-----|
| Home | http://localhost:3000 |
| API Gateway | http://localhost:8000 |

## 📂 Project Structure

```
web/
├── src/
│   ├── app/              # Next.js App Router
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── providers.tsx  # Redux Provider
│   ├── store/            # Redux Store
│   │   ├── index.ts      # Store configuration
│   │   └── slices/
│   │       ├── authSlice.ts   # Auth state
│   │       └── cartSlice.ts   # Cart state
│   ├── lib/
│   │   ├── api/
│   │   │   └── client.ts # Axios client
│   │   └── utils.ts
│   └── components/       # React components
├── run.sh                # ✅ Start script
├── stop.sh               # ✅ Stop script
└── package.json
```

## 🔧 Redux Store

### Auth Slice
```typescript
State:
- user: User | null
- token: string | null
- isAuthenticated: boolean
- isLoading: boolean

Actions:
- login(credentials)
- logout()
- fetchCurrentUser()
- setToken()
- clearAuth()

Selectors:
- selectUser
- selectIsAuthenticated
```

### Cart Slice
```typescript
State:
- items: CartItem[]

Actions:
- addItem(item)
- removeItem(product_id)
- updateQuantity(product_id, quantity)
- clearCart()

Selectors:
- selectCartTotalPrice
- selectCartTotalItems
- selectCartGroupedByVendor

Business Rules:
- Max 99 quantity per item
- Max 100 items in cart
```

## 🔐 API Client

```typescript
Base URL: http://localhost:8000 (API Gateway)

Interceptors:
- Request: Add JWT token from localStorage
- Response: Handle 401 (redirect to login)

Usage:
import { apiClient } from '@/lib/api/client';
const response = await apiClient.get('/api/v1/products');
```

## 📦 Dependencies

```json
{
  "next": "^15.x",
  "react": "^19.x",
  "typescript": "^5.x",
  "@reduxjs/toolkit": "^2.x",
  "react-redux": "^9.x",
  "axios": "^1.x",
  "tailwindcss": "^4.x"
}
```

## 🎯 Key Features

✅ **Redux Toolkit** - Modern Redux with less boilerplate  
✅ **TypeScript** - Type-safe development  
✅ **Shadcn/UI** - Beautiful, accessible components  
✅ **Axios Interceptors** - JWT handling  
✅ **Cart Management** - Full shopping cart logic  
✅ **Auth State** - Login/logout with JWT  
✅ **run.sh/stop.sh** - Service management  

## 📝 Logs

Logs được lưu tại: `../../logs/frontend.log`

```bash
# View logs
tail -f ../../logs/frontend.log
```

## 👨‍💻 Development

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Using scripts
bash run.sh    # Start with logging
bash stop.sh   # Stop gracefully
```

## 🎊 Summary

Frontend is a **modern React application** with:
- ✅ Next.js 14 (App Router)
- ✅ Redux Toolkit for state
- ✅ Shadcn/UI components
- ✅ Tailwind CSS styling
- ✅ JWT authentication
- ✅ Shopping cart
- ✅ run.sh/stop.sh scripts
- ✅ Logging to `logs/` folder
- ✅ Production ready

---

**Service Running:**
- 🌐 Frontend: http://localhost:3000
- 🔌 API Gateway: http://localhost:8000

**Logs:**
- 📝 `../../logs/frontend.log`
- 🔢 `../../logs/frontend.pid`
