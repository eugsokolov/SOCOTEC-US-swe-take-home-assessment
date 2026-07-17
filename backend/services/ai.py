import json
import os
import re
from dataclasses import dataclass

from openai import OpenAI
from sqlalchemy.orm import Session

from models import Conversation, Document, Message
from services.chunks import Chunk, format_chunk_context, quote_in_chunk, retrieve_chunks


client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

SYSTEM_PROMPT = """You are InspectorAI, an assistant that helps engineers and project managers \
analyze construction inspection reports.

Answer ONLY using the retrieved excerpts provided below. If the excerpts are insufficient, \
say so clearly rather than guessing.

You must respond with a JSON object of this exact shape:
{
  "answer": "<natural-language reply; you may include inline markers like [C1] after claims>",
  "citations": [
    {
      "chunk_id": "C1",
      "quote": "<short verbatim quote copied from that chunk>"
    }
  ]
}

Citation rules:
- Cite every chunk you relied on. Use only chunk IDs that appear in the retrieved excerpts.
- Each citation MUST include a quote that appears verbatim (modulo whitespace) in that chunk.
- If you cannot ground the answer in any excerpt, return "citations": [].
- Do not invent chunk IDs, document names, or quotes.
- Prefer one citation per supporting claim; multiple citations are fine when needed."""


_INLINE_CITATION = re.compile(r"\[(C\d+)\]")


@dataclass
class Citation:
    document_id: int
    document_name: str
    chunk_id: str
    quote: str

    def to_dict(self) -> dict:
        return {
            "document_id": self.document_id,
            "document_name": self.document_name,
            "chunk_id": self.chunk_id,
            "quote": self.quote,
        }


@dataclass
class AIResponse:
    content: str
    citations: list[Citation]


def build_messages(
    conversation_id: int, query: str, db: Session
) -> tuple[list[dict], list[Chunk]]:
    conversation = (
        db.query(Conversation).filter(Conversation.id == conversation_id).one_or_none()
    )
    documents: list[Document] = list(conversation.documents) if conversation else []
    chunks = retrieve_chunks(documents, query)

    system_content = SYSTEM_PROMPT + "\n\n" + format_chunk_context(chunks)
    messages: list[dict] = [{"role": "system", "content": system_content}]

    history = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    # History already includes the just-committed user turn.
    for msg in history:
        messages.append({"role": msg.role, "content": msg.content})

    return messages, chunks


def _validate_citations(raw_citations, chunks: list[Chunk]) -> list[Citation]:
    """Keep citations whose chunk_id was retrieved and whose quote appears in that chunk."""
    by_id = {c.chunk_id: c for c in chunks}
    validated: list[Citation] = []
    seen: set[tuple[str, str]] = set()

    if not isinstance(raw_citations, list):
        return validated

    for item in raw_citations:
        if not isinstance(item, dict):
            continue
        chunk_id = item.get("chunk_id")
        quote = item.get("quote")
        if not isinstance(chunk_id, str) or not isinstance(quote, str):
            continue
        chunk_id = chunk_id.strip()
        quote = quote.strip()
        chunk = by_id.get(chunk_id)
        if not chunk or not quote_in_chunk(quote, chunk.text):
            continue
        key = (chunk_id, quote.lower())
        if key in seen:
            continue
        seen.add(key)
        validated.append(
            Citation(
                document_id=chunk.document_id,
                document_name=chunk.document_name,
                chunk_id=chunk_id,
                quote=quote,
            )
        )

    return validated


def _strip_invalid_inline_markers(answer: str, valid_ids: set[str]) -> str:
    """Remove [Cn] markers that were not validated as citations."""

    def repl(match: re.Match) -> str:
        return match.group(0) if match.group(1) in valid_ids else ""

    cleaned = _INLINE_CITATION.sub(repl, answer)
    return re.sub(r"[ \t]+\n", "\n", re.sub(r" {2,}", " ", cleaned)).strip()


def get_ai_response(conversation_id: int, user_message: str, db: Session) -> AIResponse:
    messages, chunks = build_messages(conversation_id, user_message, db)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=1000,
        temperature=0.1,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content or "{}"
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return AIResponse(content=raw, citations=[])

    answer = payload.get("answer")
    if not isinstance(answer, str) or not answer.strip():
        answer = raw

    citations = _validate_citations(payload.get("citations"), chunks)
    valid_ids = {c.chunk_id for c in citations}
    answer = _strip_invalid_inline_markers(answer.strip(), valid_ids)

    return AIResponse(content=answer, citations=citations)
