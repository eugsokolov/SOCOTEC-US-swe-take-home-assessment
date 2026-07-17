import { useEffect, useState } from "react";
import { api } from "./api/client";
import { DocumentPanel } from "./components/DocumentPanel";
import { ChatPanel } from "./components/ChatPanel";

const styles = {
  app: { display: "flex", flexDirection: "column", height: "100vh" },
  topbar: {
    height: 44,
    background: "#0a1628",
    color: "#c5d5e8",
    display: "flex",
    alignItems: "center",
    padding: "0 16px",
    gap: 12,
    flexShrink: 0,
  },
  logo: { fontWeight: 700, fontSize: 14, color: "#fff", letterSpacing: "0.02em" },
  body: { flex: 1, display: "flex", overflow: "hidden" },
  sidebar: {
    width: 200,
    borderRight: "1px solid #e5e7eb",
    background: "#f9fafb",
    display: "flex",
    flexDirection: "column",
    overflow: "hidden",
  },
  sidebarHeader: {
    padding: "12px 16px",
    borderBottom: "1px solid #e5e7eb",
    fontWeight: 600,
    fontSize: 12,
    color: "#6b7280",
    letterSpacing: "0.06em",
    textTransform: "uppercase",
  },
  convList: { flex: 1, overflowY: "auto" },
  convItem: {
    padding: "10px 16px",
    cursor: "pointer",
    fontSize: 12,
    color: "#374151",
    borderBottom: "1px solid #f3f4f6",
    lineHeight: 1.4,
  },
};

export default function App() {
  const [conversations, setConversations] = useState([]);
  const [activeConversation, setActiveConversation] = useState(null);
  const [selectedDocIds, setSelectedDocIds] = useState([]);

  async function loadConversations() {
    try {
      const convs = await api.listConversations();
      setConversations(convs);
      return convs;
    } catch (err) {
      console.error("Failed to load conversations:", err);
      return [];
    }
  }

  async function handleFirstMessage() {
    const convs = await loadConversations();
    if (!convs) return;
    setActiveConversation((prev) => {
      if (!prev) return prev;
      const updated = convs.find((c) => c.id === prev.id);
      return updated ? { ...prev, ...updated } : prev;
    });
  }

  useEffect(() => {
    loadConversations();
  }, []);

  function toggleDocSelect(id) {
    setSelectedDocIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    );
  }

  async function startConversation(docIds) {
    const conv = await api.createConversation(docIds);
    setActiveConversation(conv);
    setSelectedDocIds([]);
    await loadConversations();
  }

  return (
    <div style={styles.app}>
      <div style={styles.topbar}>
        <span style={styles.logo}>InspectorAI</span>
        <span style={{ fontSize: 11, color: "#4a6080" }}>· SOCOTEC US</span>
      </div>

      <div style={styles.body}>
        <DocumentPanel
          selectedIds={selectedDocIds}
          onToggleSelect={toggleDocSelect}
          onStartConversation={startConversation}
        />

        <div style={styles.sidebar}>
          <div style={styles.sidebarHeader}>Conversations</div>
          <div style={styles.convList}>
            {conversations.length === 0 && (
              <div style={{ padding: "12px 16px", color: "#9ca3af", fontSize: 12 }}>
                None yet
              </div>
            )}
            {conversations.map((c) => (
              <div
                key={c.id}
                style={{
                  ...styles.convItem,
                  background: activeConversation?.id === c.id ? "#eff6ff" : "transparent",
                  fontWeight: activeConversation?.id === c.id ? 600 : 400,
                }}
                onClick={() => setActiveConversation(c)}
              >
                {c.title ?? `Conversation #${c.id}`}
              </div>
            ))}
          </div>
        </div>

        <ChatPanel
          conversationId={activeConversation?.id}
          conversationTitle={activeConversation?.title}
          onFirstMessage={handleFirstMessage}
        />
      </div>
    </div>
  );
}
