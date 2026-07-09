import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axiosClient from '../../api/axiosClient';

export const sendChatMessage = createAsyncThunk(
  'chat/sendChatMessage',
  async ({ session_id, message }) => {
    const res = await axiosClient.post('/chat/message', { session_id, message });
    return res.data;
  }
);

export const fetchChatHistory = createAsyncThunk(
  'chat/fetchChatHistory',
  async (sessionId) => {
    const res = await axiosClient.get(`/chat/history/${sessionId}`);
    return res.data;
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    sessionId: 'session-' + Date.now(),
    messages: [], // { role: 'user' | 'assistant', message: string }
    lastToolCalls: [],
    lastInteractionId: null,
    status: 'idle',
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state, action) => {
        state.status = 'loading';
        state.messages.push({ role: 'user', message: action.meta.arg.message });
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.status = 'succeeded';
        state.messages.push({ role: 'assistant', message: action.payload.reply });
        state.lastToolCalls = action.payload.tool_calls;
        state.lastInteractionId = action.payload.interaction_id;
      })
      .addCase(sendChatMessage.rejected, (state) => {
        state.status = 'failed';
        state.messages.push({
          role: 'assistant',
          message: '⚠️ Something went wrong reaching the AI assistant.',
        });
      })
      .addCase(fetchChatHistory.fulfilled, (state, action) => {
        state.messages = action.payload.map((m) => ({ role: m.role, message: m.message }));
      });
  },
});

export default chatSlice.reducer;