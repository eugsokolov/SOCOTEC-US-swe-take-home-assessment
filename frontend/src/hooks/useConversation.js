import { useState, useEffect } from "react";
import { api } from "../api/client";

export function useConversation(conversationId) {
  const [messages, setMessages] = useState([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!conversationId) {
      setMessages([]);
      return;
    }
    loadMessages();
  }, []);

  async function loadMessages() {
    setError(null);
    try {
      const data = await api.getMessages(conversationId);
      setMessages(data);
    } catch (err) {
      setError(err.message);
    }
  }

  async function sendMessage(content) {
    setSending(true);
    setError(null);
    try {
      const response = await api.sendMessage(conversationId, content);
      setMessages((prev) => [
        ...prev,
        { id: Date.now(), role: "user", content, conversation_id: conversationId },
        response,
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  }

  return { messages, sending, error, sendMessage };
}
