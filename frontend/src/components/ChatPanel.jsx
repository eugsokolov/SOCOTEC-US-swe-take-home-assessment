import { useState, useRef, useEffect } from "react";
import { useConversation } from "../hooks/useConversation";

const styles = {
  panel: { flex: 1, display: "flex", flexDirection: "column", overflow: "hidden" },
  empty: {
    flex: 1,
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    color: "#9ca3af",
    fontSize: 14,
    flexDirection: "column",
    gap: 8,
  },
  header: {
    padding: "12px 16px",
    borderBottom: "1px solid #e5e7eb",
    fontWeight: 600,
    fontSize: 13,
    color: "#374151",
    background: "#fff",
    display: "flex",
    alignItems: "center",
    gap: 12,
  },
  messages: { flex: 1, overflowY: "auto", padding: 16, display: "flex", flexDirection: "column", gap: 12 },
  bubble: {
    padding: "10px 14px",
    borderRadius: 8,
    fontSize: 13,
    lineHeight: 1.6,
    whiteSpace: "pre-wrap",
  },
  userBubble: { alignSelf: "flex-end", maxWidth: "70%", background: "#0047ab", color: "#fff" },
  assistantBubble: { background: "#fff", border: "1px solid #e5e7eb", color: "#111827" },
  inputRow: {
    padding: 12,
    borderTop: "1px solid #e5e7eb",
    background: "#fff",
    display: "flex",
    gap: 8,
  },
  input: {
    flex: 1,
    border: "1px solid #d1d5db",
    borderRadius: 6,
    padding: "8px 12px",
    fontSize: 13,
    outline: "none",
    resize: "none",
    fontFamily: "inherit",
  },
  sendBtn: {
    background: "#0047ab",
    color: "#fff",
    border: "none",
    borderRadius: 6,
    padding: "8px 16px",
    fontWeight: 600,
    fontSize: 13,
    alignSelf: "flex-end",
  },
  error: { color: "#b91c1c", fontSize: 12, padding: "0 16px 8px" },
  thinking: { alignSelf: "flex-start", color: "#9ca3af", fontSize: 12, fontStyle: "italic" },
  messageBlock: { display: "flex", flexDirection: "column", gap: 6, maxWidth: "70%", alignSelf: "flex-start" },
  citations: {
    fontSize: 11,
    color: "#6b7280",
    paddingLeft: 2,
    display: "flex",
    flexDirection: "column",
    gap: 6,
  },
  citationsLabel: { fontWeight: 600, color: "#4b5563" },
  citationItem: {
    borderLeft: "2px solid #d1d5db",
    paddingLeft: 8,
    display: "flex",
    flexDirection: "column",
    gap: 2,
  },
  citationDoc: { fontWeight: 600, color: "#374151" },
  citationQuote: { fontStyle: "italic", color: "#6b7280" },
  citationMeta: { color: "#9ca3af", fontSize: 10 },
};

export function ChatPanel({ conversationId, conversationTitle, onFirstMessage }) {
  const { messages, sending, error, sendMessage } = useConversation(conversationId);
  const [draft, setDraft] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  if (!conversationId) {
    return (
      <div style={styles.panel}>
        <div style={styles.empty}>
          <div style={{ fontSize: 24 }}>💬</div>
          <div>Select documents and start a conversation</div>
        </div>
      </div>
    );
  }

  async function handleSend(e) {
    e.preventDefault();
    if (!draft.trim() || sending) return;
    const content = draft.trim();
    const isFirstMessage = messages.length === 0;
    setDraft("");
    await sendMessage(content);
    if (isFirstMessage) onFirstMessage?.();
  }

  function handleKeyDown(e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend(e);
    }
  }

  return (
    <div style={styles.panel}>
      <div style={styles.header}>
        <span>{conversationTitle ?? `Conversation #${conversationId}`}</span>
      </div>

      <div style={styles.messages}>
        {messages.length === 0 && !sending && (
          <div style={{ color: "#9ca3af", fontSize: 12, textAlign: "center", marginTop: 24 }}>
            Ask a question about the selected documents.
          </div>
        )}
        {messages.map((msg) =>
          msg.role === "user" ? (
            <div key={msg.id} style={{ ...styles.bubble, ...styles.userBubble }}>
              {msg.content}
            </div>
          ) : (
            <div key={msg.id} style={styles.messageBlock}>
              <div style={{ ...styles.bubble, ...styles.assistantBubble }}>{msg.content}</div>
              <div style={styles.citations}>
                {msg.citations?.length > 0 ? (
                  <>
                    <span style={styles.citationsLabel}>Sources</span>
                    {msg.citations.map((c, i) => (
                      <div key={`${c.chunk_id}-${i}`} style={styles.citationItem}>
                        <span style={styles.citationDoc}>{c.document_name}</span>
                        <span style={styles.citationQuote}>“{c.quote}”</span>
                        <span style={styles.citationMeta}>{c.chunk_id}</span>
                      </div>
                    ))}
                  </>
                ) : (
                  <span>No document sources cited</span>
                )}
              </div>
            </div>
          )
        )}
        {sending && <div style={styles.thinking}>Thinking…</div>}
        {error && <div style={styles.error}>{error}</div>}
        <div ref={bottomRef} />
      </div>

      <form style={styles.inputRow} onSubmit={handleSend}>
        <textarea
          style={styles.input}
          rows={2}
          placeholder="Ask a question… (Enter to send, Shift+Enter for newline)"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={sending}
        />
        <button style={styles.sendBtn} type="submit" disabled={sending || !draft.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}
