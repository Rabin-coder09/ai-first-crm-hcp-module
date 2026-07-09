import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axiosClient from '../../api/axiosClient';

export const fetchHcps = createAsyncThunk('hcps/fetchHcps', async (search = '') => {
  const res = await axiosClient.get('/hcps/', { params: { search } });
  return res.data;
});

const hcpsSlice = createSlice({
  name: 'hcps',
  initialState: {
    list: [],
    status: 'idle',
  },
  reducers: {},
  extraReducers: (builder) => {
    builder.addCase(fetchHcps.fulfilled, (state, action) => {
      state.list = action.payload;
      state.status = 'succeeded';
    });
  },
});

export default hcpsSlice.reducer;