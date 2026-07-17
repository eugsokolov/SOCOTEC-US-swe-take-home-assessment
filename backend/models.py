import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Table, JSON
from sqlalchemy.orm import relationship
from database import Base


conversation_documents = Table(
    "conversation_documents",
    Base.metadata,
    Column(
        "conversation_id", Integer, ForeignKey("conversations.id", ondelete="CASCADE")
    ),
    Column("document_id", Integer, ForeignKey("documents.id", ondelete="CASCADE")),
)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    @property
    def content_length(self) -> int:
        return len(self.content)


class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    messages = relationship(
        "Message", back_populates="conversation", cascade="all, delete-orphan"
    )
    documents = relationship("Document", secondary=conversation_documents)

    @property
    def document_ids(self) -> list[int]:
        return [d.id for d in self.documents]

    @property
    def message_count(self) -> int:
        return len(self.messages)


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(
        Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False
    )
    role = Column(String(20), nullable=False)  # "user" or "assistant"
    content = Column(Text, nullable=False)
    # Structured citations for assistant messages; null for user messages.
    # Shape: [{document_id, document_name, chunk_id, quote}, ...]
    citations = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")

    @property
    def content_length(self) -> int:
        return len(self.content)
