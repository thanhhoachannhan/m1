/**
 * Cart Slice - Shopping Cart State Management
 */
import { createSlice, PayloadAction } from '@reduxjs/toolkit';

export interface CartItem {
  product_id: string;
  name: string;
  price: number;
  quantity: number;
  image?: string;
  vendor_id: string;
  vendor_name: string;
}

interface CartState {
  items: CartItem[];
}

const initialState: CartState = {
  items: [],
};

const cartSlice = createSlice({
  name: 'cart',
  initialState,
  reducers: {
    addItem: (state, action: PayloadAction<CartItem>) => {
      const existingItem = state.items.find(
        (item) => item.product_id === action.payload.product_id
      );
      
      if (existingItem) {
        // Item exists, increase quantity
        const newQuantity = existingItem.quantity + action.payload.quantity;
        if (newQuantity > 99) {
          throw new Error('Maximum quantity per item is 99');
        }
        existingItem.quantity = newQuantity;
      } else {
        // New item
        if (state.items.length >= 100) {
          throw new Error('Cart is full (max 100 items)');
        }
        state.items.push(action.payload);
      }
    },
    
    removeItem: (state, action: PayloadAction<string>) => {
      state.items = state.items.filter(
        (item) => item.product_id !== action.payload
      );
    },
    
    updateQuantity: (state, action: PayloadAction<{ product_id: string; quantity: number }>) => {
      const item = state.items.find((item) => item.product_id === action.payload.product_id);
      if (item) {
        if (action.payload.quantity <= 0) {
          // Remove item if quantity is 0
          state.items = state.items.filter((item) => item.product_id !== action.payload.product_id);
        } else if (action.payload.quantity <= 99) {
          item.quantity = action.payload.quantity;
        }
      }
    },
    
    clearCart: (state) => {
      state.items = [];
    },
  },
});

export const { addItem, removeItem, updateQuantity, clearCart } = cartSlice.actions;
export default cartSlice.reducer;

// Selectors
export const selectCartItems = (state: { cart: CartState }) => state.cart.items;

export const selectCartTotalPrice = (state: { cart: CartState }) => {
  return state.cart.items.reduce((total, item) => {
    return total + item.price * item.quantity;
  }, 0);
};

export const selectCartTotalItems = (state: { cart: CartState }) => {
  return state.cart.items.reduce((total, item) => {
    return total + item.quantity;
  }, 0);
};

export const selectCartGroupedByVendor = (state: { cart: CartState }) => {
  const grouped: Record<string, CartItem[]> = {};
  
  state.cart.items.forEach((item) => {
    if (!grouped[item.vendor_id]) {
      grouped[item.vendor_id] = [];
    }
    grouped[item.vendor_id].push(item);
  });
  
  return Object.entries(grouped).map(([vendor_id, items]) => ({
    vendor_id,
    vendor_name: items[0].vendor_name,
    items,
    subtotal: items.reduce((sum, item) => sum + item.price * item.quantity, 0),
  }));
};

