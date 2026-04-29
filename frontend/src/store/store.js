import { configureStore } from "@reduxjs/toolkit";

import interactionReducer from "../features/interaction/interactionSlice.js";

export const store = configureStore({
  reducer: {
    interaction: interactionReducer,
  },
});

