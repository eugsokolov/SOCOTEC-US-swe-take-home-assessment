import datetime
from pydantic import BaseModel
from dataclasses import dataclass


class DocumentCreate(BaseModel):
    name: str
    content: str


class DocumentSummary(BaseModel):
    id: int
    name: str
    created_at: datetime.datetime
    content_length: int

    model_config = {"from_attributes": True}


class DocumentOut(DocumentSummary):
    content: str

    model_config = {"from_attributes": True}


class ConversationCreate(BaseModel):
    document_ids: list[int] = []


class ConversationSummary(BaseModel):
    id: int
    title: str | None
    created_at: datetime.datetime
    message_count: int

    model_config = {"from_attributes": True}


class ConversationOut(ConversationSummary):
    document_ids: list[int]

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    content: str


class CitationOut(BaseModel):
    document_id: int
    document_name: str
    chunk_id: str
    quote: str


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    citations: list[CitationOut] | None = None
    created_at: datetime.datetime

    model_config = {"from_attributes": True}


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


@dataclass(frozen=True)
class Chunk:
    """A labeled excerpt provided to the model for a single request."""

    chunk_id: str  # request-scoped label, e.g. "C1"
    document_id: int
    document_name: str
    text: str
    index: int  # position within its source document
