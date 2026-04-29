import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

import { api } from "../../services/api.js";

const today = new Date();

const initialDraft = {
  hcp_name: "",
  interaction_type: "Meeting",
  interaction_date: today.toISOString().slice(0, 10),
  interaction_time: today.toTimeString().slice(0, 5),
  attendees: [],
  topics_discussed: "",
  materials_shared: [],
  samples_distributed: [],
  sentiment: "Neutral",
  outcomes: "",
  follow_up_actions: "",
  ai_summary: "",
  extracted_entities: {},
};

const createInitialDraft = () => ({
  ...initialDraft,
  attendees: [],
  materials_shared: [],
  samples_distributed: [],
  extracted_entities: {},
});

export const saveInteraction = createAsyncThunk("interaction/save", async (draft) => {
  const payload = {
    ...draft,
    interaction_time: draft.interaction_time.length === 5 ? `${draft.interaction_time}:00` : draft.interaction_time,
  };
  return api.createInteraction(payload);
});

export const sendAgentMessage = createAsyncThunk(
  "interaction/chat",
  async ({ message, draft, interactionId }) => api.chat(message, draft, interactionId),
);

const interactionSlice = createSlice({
  name: "interaction",
  initialState: {
    draft: createInitialDraft(),
    interactionId: null,
    chat: [
      {
        role: "assistant",
        text: "Log interaction details here, or ask for help with follow-ups, approved materials, or compliance checks.",
      },
    ],
    suggestions: [
      "Schedule follow-up meeting in 2 weeks",
      "Send approved clinical efficacy PDF",
      "Add HCP to education invite list",
    ],
    status: "idle",
    error: null,
  },
  reducers: {
    updateDraftField(state, action) {
      const { field, value } = action.payload;
      state.draft[field] = value;
    },
    addListItem(state, action) {
      const { field, value } = action.payload;
      if (value.trim()) {
        state.draft[field].push(value.trim());
      }
    },
    removeListItem(state, action) {
      const { field, index } = action.payload;
      state.draft[field].splice(index, 1);
    },
    appendUserMessage(state, action) {
      state.chat.push({ role: "user", text: action.payload });
    },
    resetDraft(state) {
      state.draft = createInitialDraft();
      state.interactionId = null;
      state.error = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(saveInteraction.pending, (state) => {
        state.status = "saving";
        state.error = null;
      })
      .addCase(saveInteraction.fulfilled, (state, action) => {
        state.status = "saved";
        state.interactionId = action.payload.id;
        state.chat.push({ role: "assistant", text: `Saved interaction #${action.payload.id}.` });
      })
      .addCase(saveInteraction.rejected, (state, action) => {
        state.status = "error";
        state.error = action.error.message;
      })
      .addCase(sendAgentMessage.pending, (state) => {
        state.status = "thinking";
        state.error = null;
      })
      .addCase(sendAgentMessage.fulfilled, (state, action) => {
        state.status = "idle";
        state.draft = { ...state.draft, ...action.payload.draft };
        state.suggestions = action.payload.suggestions || [];
        if (action.payload.interaction?.id) {
          state.interactionId = action.payload.interaction.id;
        }
        state.chat.push({ role: "assistant", text: action.payload.reply });
      })
      .addCase(sendAgentMessage.rejected, (state, action) => {
        state.status = "error";
        state.error = action.error.message;
        state.chat.push({ role: "assistant", text: action.error.message });
      });
  },
});

export const { updateDraftField, addListItem, removeListItem, appendUserMessage, resetDraft } = interactionSlice.actions;
export default interactionSlice.reducer;
