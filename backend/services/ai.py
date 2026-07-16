import os

from openai import OpenAI
from sqlalchemy.orm import Session

from models import Conversation, Document, Message


client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

SYSTEM_PROMPT = """You are InspectorAI, an assistant that helps engineers and project managers \
analyze construction inspection reports.

Answer questions based only on the documents provided. If a question cannot be answered \
from the available documents, say so clearly rather than guessing. \
Be precise and reference specific findings when relevant."""


def build_document_context(documents: list[Document]) -> str:
    if not documents:
        raise ValueError("Must have documents to build from!")

    context = "The following inspection documents are available:\n\n"
    for doc in documents:
        context += f"=== {doc.name} ===\n{doc.content}\n\n"
    return context


def build_messages(conversation_id: int, user_message: str, db: Session) -> list[dict]:
    conversation = (
        db.query(Conversation).filter(Conversation.id == conversation_id).one_or_none()
    )
    documents = conversation.documents if conversation else []

    doc_context = build_document_context(documents)
    system_content = SYSTEM_PROMPT + ("\n\n" + doc_context if doc_context else "")

    messages = [{"role": "system", "content": system_content}]

    history = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .all()
    )

    for msg in history:
        messages.append({"role": msg.role, "content": msg.content})

    messages.append({"role": "user", "content": user_message})
    return messages


def get_ai_response(conversation_id: int, user_message: str, db: Session) -> str:
    messages = build_messages(conversation_id, user_message, db)

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=1000,
        temperature=0.1,
    )

    return response.choices[0].message.content
