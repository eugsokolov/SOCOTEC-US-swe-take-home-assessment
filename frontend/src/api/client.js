const BASE = "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });

  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail ?? `Request failed: ${res.status}`);
  }

  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  // Documents
  listDocuments: () => request("/api/documents/"),
  getDocument: (id) => request(`/api/documents/${id}`),
  createDocument: (name, content) =>
    request("/api/documents", {
      method: "POST",
      body: JSON.stringify({ name, content }),
    }),
  deleteDocument: (id) => request(`/api/documents/${id}`, { method: "DELETE" }),

  // Conversations
  listConversations: () => request("/api/conversations/"),
  createConversation: (documentIds) =>
    request("/api/conversations", {
      method: "POST",
      body: JSON.stringify({ document_ids: documentIds }),
    }),

  // Messages
  getMessages: (conversationId) =>
    request(`/api/conversations/${conversationId}/messages/`),
  sendMessage: (conversationId, content) =>
    request(`/api/conversations/${conversationId}/messages`, {
      method: "POST",
      body: JSON.stringify({ content }),
    }),
};
