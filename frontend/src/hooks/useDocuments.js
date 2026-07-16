import { useState, useEffect } from "react";
import { api } from "../api/client";

export function useDocuments() {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    load();
  }, []);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const data = await api.listDocuments();
      setDocuments(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function addDocument(name, content) {
    const doc = await api.createDocument(name, content);
    setDocuments((prev) => [doc, ...prev]);
    return doc;
  }

  async function removeDocument(id) {
    await api.deleteDocument(id);
    setDocuments((prev) => prev.filter((d) => d.id !== id));
  }

  return { documents, loading, error, addDocument, removeDocument };
}
