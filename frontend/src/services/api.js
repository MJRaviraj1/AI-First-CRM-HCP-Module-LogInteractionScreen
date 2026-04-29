const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
    ...options,
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail || "Request failed");
  }

  return response.json();
}

export const api = {
  createInteraction(payload) {
    return request("/interactions", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
  chat(message, draft, interactionId) {
    return request("/agent/chat", {
      method: "POST",
      body: JSON.stringify({ message, draft, interaction_id: interactionId || null }),
    });
  },
};

