import { configureStore } from '@reduxjs/toolkit';
import interactionsReducer from '../features/interactions/interactionsSlice';
import chatReducer from '../features/chat/chatSlice';
import hcpsReducer from '../features/hcps/hcpsSlice';
import uiReducer from '../features/ui/uiSlice';

export const store = configureStore({
  reducer: {
    interactions: interactionsReducer,
    chat: chatReducer,
    hcps: hcpsReducer,
    ui: uiReducer,
  },
});