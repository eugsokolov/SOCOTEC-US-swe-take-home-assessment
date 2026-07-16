import { useState } from "react";
import { useDocuments } from "../hooks/useDocuments";

const styles = {
  panel: {
    width: 300,
    flexShrink: 0,
    borderRight: "1px solid #e5e7eb",
    display: "flex",
    flexDirection: "column",
    background: "#fff",
    overflow: "hidden",
  },
  header: {
    padding: "12px 16px",
    borderBottom: "1px solid #e5e7eb",
    fontWeight: 600,
    fontSize: 13,
    color: "#374151",
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
  },
  list: { flex: 1, overflowY: "auto", padding: "8px 0" },
  docItem: {
    display: "flex",
    alignItems: "center",
    gap: 8,
    padding: "8px 16px",
    cursor: "pointer",
    userSelect: "none",
  },
  docName: { flex: 1, fontSize: 13, color: "#111827", lineHeight: 1.4 },
  docMeta: { fontSize: 11, color: "#9ca3af", marginTop: 2 },
  deleteBtn: {
    background: "none",
    border: "none",
    color: "#9ca3af",
    fontSize: 16,
    padding: "0 4px",
    lineHeight: 1,
  },
  form: { borderTop: "1px solid #e5e7eb", padding: 12, display: "flex", flexDirection: "column", gap: 8 },
  input: {
    border: "1px solid #d1d5db",
    borderRadius: 4,
    padding: "6px 8px",
    fontSize: 13,
    outline: "none",
    width: "100%",
  },
  textarea: {
    border: "1px solid #d1d5db",
    borderRadius: 4,
    padding: "6px 8px",
    fontSize: 12,
    outline: "none",
    resize: "vertical",
    minHeight: 80,
    width: "100%",
    fontFamily: "inherit",
  },
  submitBtn: {
    background: "#0047ab",
    color: "#fff",
    border: "none",
    borderRadius: 4,
    padding: "7px 12px",
    fontSize: 13,
    fontWeight: 600,
  },
  startBtn: {
    margin: "8px 12px",
    background: "#16a34a",
    color: "#fff",
    border: "none",
    borderRadius: 4,
    padding: "8px 12px",
    fontSize: 13,
    fontWeight: 600,
  },
  error: { color: "#b91c1c", fontSize: 12, padding: "0 16px 8px" },
};

export function DocumentPanel({ selectedIds, onToggleSelect, onStartConversation }) {
  const { documents, loading, error, addDocument, removeDocument } = useDocuments();
  const [name, setName] = useState("");
  const [content, setContent] = useState("");
  const [adding, setAdding] = useState(false);
  const [formError, setFormError] = useState(null);

  async function handleAdd(e) {
    e.preventDefault();
    if (!name.trim() || !content.trim()) {
      setFormError("Name and content are required.");
      return;
    }
    setAdding(true);
    setFormError(null);
    try {
      await addDocument(name.trim(), content.trim());
      setName("");
      setContent("");
    } catch (err) {
      setFormError(err.message);
    } finally {
      setAdding(false);
    }
  }

  async function handleDelete(e, id) {
    e.stopPropagation();
    try {
      await removeDocument(id);
    } catch (err) {
      console.error(err);
    }
  }

  return (
    <div style={styles.panel}>
      <div style={styles.header}>
        <span>Documents</span>
        <span style={{ fontSize: 11, color: "#6b7280", fontWeight: 400 }}>
          {selectedIds.length} selected
        </span>
      </div>

      <div style={styles.list}>
        {loading && <div style={{ padding: "12px 16px", color: "#6b7280" }}>Loading…</div>}
        {error && <div style={styles.error}>{error}</div>}
        {!loading && documents.length === 0 && (
          <div style={{ padding: "12px 16px", color: "#9ca3af", fontSize: 12 }}>
            No documents yet. Add one below.
          </div>
        )}
        {documents.map((doc) => (
          <div
            key={doc.id}
            style={{
              ...styles.docItem,
              background: selectedIds.includes(doc.id) ? "#eff6ff" : "transparent",
            }}
            onClick={() => onToggleSelect(doc.id)}
          >
            <input
              type="checkbox"
              checked={selectedIds.includes(doc.id)}
              onChange={() => onToggleSelect(doc.id)}
              onClick={(e) => e.stopPropagation()}
            />
            <div style={{ flex: 1 }}>
              <div style={styles.docName}>{doc.name}</div>
              <div style={styles.docMeta}>
                {(doc.content_length / 1000).toFixed(1)}k chars ·{" "}
                {new Date(doc.created_at).toLocaleDateString()}
              </div>
            </div>
            <button style={styles.deleteBtn} onClick={(e) => handleDelete(e, doc.id)} title="Delete">
              ×
            </button>
          </div>
        ))}
      </div>

      {selectedIds.length > 0 && (
        <button style={styles.startBtn} onClick={() => onStartConversation(selectedIds)}>
          Start conversation ({selectedIds.length})
        </button>
      )}

      <form style={styles.form} onSubmit={handleAdd}>
        <input
          style={styles.input}
          placeholder="Document name"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
        <textarea
          style={styles.textarea}
          placeholder="Paste document content…"
          value={content}
          onChange={(e) => setContent(e.target.value)}
        />
        {formError && <div style={{ color: "#b91c1c", fontSize: 12 }}>{formError}</div>}
        <button style={styles.submitBtn} type="submit" disabled={adding}>
          {adding ? "Adding…" : "Add document"}
        </button>
      </form>
    </div>
  );
}
