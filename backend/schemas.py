import datetime
from pydantic import BaseModel


class DocumentCreate(BaseModel):
    name: str
    content: str


class DocumentSummary(BaseModel):
    id: int
    name: str
    created_at: datetime.datetime
    content_length: int

    model_config = {"from_attributes": True}


class DocumentOut(BaseModel):
    id: int
    name: str
    content: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}


class ConversationCreate(BaseModel):
    document_ids: list[int] = []


class ConversationSummary(BaseModel):
    id: int
    title: str | None
    created_at: datetime.datetime
    message_count: int

    model_config = {"from_attributes": True}


class ConversationOut(BaseModel):
    id: int
    title: str | None
    created_at: datetime.datetime
    document_ids: list[int]

    model_config = {"from_attributes": True}


class MessageCreate(BaseModel):
    content: str


class MessageOut(BaseModel):
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: datetime.datetime

    model_config = {"from_attributes": True}
