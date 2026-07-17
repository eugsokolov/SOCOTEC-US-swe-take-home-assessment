"""Split documents into labeled chunks and retrieve the most relevant ones."""

from __future__ import annotations

import re
from dataclasses import dataclass

from models import Document


@dataclass(frozen=True)
class Chunk:
    """A labeled excerpt provided to the model for a single request."""

    chunk_id: str  # request-scoped label, e.g. "C1"
    document_id: int
    document_name: str
    text: str
    index: int  # position within its source document


_SECTION_SPLIT = re.compile(r"\n\s*\n+")
_TOKEN = re.compile(r"[a-z0-9]+", re.IGNORECASE)


def _normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def quote_in_chunk(quote: str, chunk_text: str) -> bool:
    """True if quote appears in chunk after whitespace normalization."""
    if not quote or not quote.strip():
        return False
    return _normalize_ws(quote) in _normalize_ws(chunk_text)


def chunk_document(document: Document) -> list[tuple[int, str]]:
    """Split a document into (index, text) pieces by blank lines / short paragraphs."""
    parts = [p.strip() for p in _SECTION_SPLIT.split(document.content) if p.strip()]
    if not parts:
        return [(0, document.content.strip())] if document.content.strip() else []

    # Merge tiny fragments so chunks stay meaningful for citation.
    merged: list[str] = []
    buf = ""
    for part in parts:
        candidate = f"{buf}\n\n{part}".strip() if buf else part
        if len(candidate) < 120 and buf:
            buf = candidate
            continue
        if buf and len(buf) < 80:
            buf = candidate
            continue
        if buf:
            merged.append(buf)
        buf = part
    if buf:
        merged.append(buf)

    return list(enumerate(merged))


def _tokenize(text: str) -> set[str]:
    return {t.lower() for t in _TOKEN.findall(text) if len(t) > 2}


def _score(query_tokens: set[str], chunk_text: str) -> float:
    if not query_tokens:
        return 0.0
    chunk_tokens = _tokenize(chunk_text)
    if not chunk_tokens:
        return 0.0
    overlap = query_tokens & chunk_tokens
    # Prefer denser overlap; slight boost for longer (more informative) chunks.
    return len(overlap) / len(query_tokens) + min(len(chunk_text), 800) / 8000.0


def retrieve_chunks(
    documents: list[Document],
    query: str,
    *,
    top_k: int = 8,
) -> list[Chunk]:
    """
    Rank document sections against the query and return top_k labeled chunks.

    Labels (C1, C2, ...) are assigned after ranking so the model only sees
    chunks that were actually retrieved for this turn.
    """
    candidates: list[tuple[float, Document, int, str]] = []
    query_tokens = _tokenize(query)

    for doc in documents:
        for index, text in chunk_document(doc):
            score = _score(query_tokens, text)
            # Always keep at least a weak score so empty/odd queries still get context.
            candidates.append((score, doc, index, text))

    if not candidates:
        return []

    # Sort by score desc, then document id / index for stability.
    candidates.sort(key=lambda c: (-c[0], c[1].id, c[2]))
    selected = candidates[:top_k]

    # If everything scored 0 (e.g. very short query), still return a few chunks
    # so the model has *some* grounded context rather than inventing.
    if selected and selected[0][0] == 0:
        selected = candidates[: min(top_k, max(3, len(documents)))]

    chunks: list[Chunk] = []
    for i, (_, doc, index, text) in enumerate(selected, start=1):
        chunks.append(
            Chunk(
                chunk_id=f"C{i}",
                document_id=doc.id,
                document_name=doc.name,
                text=text,
                index=index,
            )
        )
    return chunks


def format_chunk_context(chunks: list[Chunk]) -> str:
    if not chunks:
        return "No document excerpts were retrieved for this question."

    lines = ["Retrieved excerpts (cite only these chunk IDs):\n"]
    for chunk in chunks:
        lines.append(
            f"[{chunk.chunk_id}] Document: {chunk.document_name} (id={chunk.document_id})\n"
            f"{chunk.text}\n"
        )
    return "\n".join(lines)
