import { createSlice } from '@reduxjs/toolkit';

const uiSlice = createSlice({
  name: 'ui',
  initialState: {
    toast: null, // { id, message, tone }
  },
  reducers: {
    showToast: (state, action) => {
      state.toast = { id: Date.now(), tone: 'success', ...action.payload };
    },
    clearToast: (state) => {
      state.toast = null;
    },
  },
});

export const { showToast, clearToast } = uiSlice.actions;
export default uiSlice.reducer;