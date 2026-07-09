import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axiosClient from '../../api/axiosClient';

// Fetch list of interactions (optionally filtered by hcp_id)
export const fetchInteractions = createAsyncThunk(
  'interactions/fetchInteractions',
  async (hcpId = null) => {
    const params = hcpId ? { hcp_id: hcpId } : {};
    const res = await axiosClient.get('/interactions/', { params });
    return res.data;
  }
);

// Create a new interaction via the structured form
export const createInteraction = createAsyncThunk(
  'interactions/createInteraction',
  async (payload) => {
    const res = await axiosClient.post('/interactions/', payload);
    return res.data;
  }
);

// Update an existing interaction
export const updateInteraction = createAsyncThunk(
  'interactions/updateInteraction',
  async ({ id, payload }) => {
    const res = await axiosClient.put(`/interactions/${id}`, payload);
    return res.data;
  }
);

// Get AI follow-up suggestions
export const fetchFollowUpSuggestion = createAsyncThunk(
  'interactions/fetchFollowUpSuggestion',
  async ({ topics_discussed, sentiment }) => {
    const res = await axiosClient.post('/interactions/suggest-follow-up', null, {
      params: { topics_discussed, sentiment },
    });
    return res.data;
  }
);

const initialFormState = {
  hcp_name: '',
  interaction_type: 'meeting',
  interaction_date: new Date().toISOString(),
  attendees: '',
  topics_discussed: '',
  outcomes: '',
  follow_up_actions: '',
  sentiment: 'neutral',
  materials: [],
  samples: [],
};

const interactionsSlice = createSlice({
  name: 'interactions',
  initialState: {
    list: [],
    form: initialFormState,
    followUpSuggestion: '',
    status: 'idle', // idle | loading | succeeded | failed
    error: null,
  },
  reducers: {
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.form[field] = value;
    },
    resetForm: (state) => {
      state.form = initialFormState;
      state.followUpSuggestion = '';
    },
    addMaterial: (state, action) => {
      state.form.materials.push(action.payload);
    },
    addSample: (state, action) => {
      state.form.samples.push(action.payload);
    },
    prefillForm: (state, action) => {
      // Used by the AI chat panel to pre-fill the structured form
      state.form = { ...state.form, ...action.payload };
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.status = 'loading';
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.status = 'succeeded';
        state.list = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.status = 'failed';
        state.error = action.error.message;
      })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.list.unshift(action.payload);
        state.form = initialFormState;
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        const idx = state.list.findIndex((i) => i.id === action.payload.id);
        if (idx !== -1) state.list[idx] = action.payload;
      })
      .addCase(fetchFollowUpSuggestion.fulfilled, (state, action) => {
        state.followUpSuggestion = action.payload.suggestion;
      });
  },
});

export const { updateFormField, resetForm, addMaterial, addSample, prefillForm } =
  interactionsSlice.actions;

export default interactionsSlice.reducer;