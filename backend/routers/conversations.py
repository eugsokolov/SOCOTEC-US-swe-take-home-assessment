from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Conversation, Message, Document
from services.ai import get_ai_response
import schemas

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.post("", response_model=schemas.ConversationOut, status_code=201)
def create_conversation(
    payload: schemas.ConversationCreate, db: Session = Depends(get_db)
) -> schemas.ConversationOut:
    conversation = Conversation()

    if payload.document_ids:
        documents = (
            db.query(Document).filter(Document.id.in_(payload.document_ids)).all()
        )
        if len(documents) != len(payload.document_ids):
            raise HTTPException(
                status_code=404, detail="One or more documents not found"
            )
        conversation.documents = documents

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return schemas.ConversationOut.model_validate(conversation)


@router.get("/", response_model=list[schemas.ConversationSummary])
def list_conversations(
    db: Session = Depends(get_db),
) -> list[schemas.ConversationSummary]:
    conversations = (
        db.query(Conversation).order_by(Conversation.created_at.desc()).all()
    )
    return [schemas.ConversationSummary.model_validate(c) for c in conversations]


@router.post("/{conversation_id}/messages", response_model=schemas.MessageOut)
def send_message(
    conversation_id: int, payload: schemas.MessageCreate, db: Session = Depends(get_db)
) -> schemas.MessageOut:
    conversation = (
        db.query(Conversation).filter(Conversation.id == conversation_id).first()
    )
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if not payload.content.strip():
        raise HTTPException(status_code=422, detail="Message content cannot be empty")

    user_msg = Message(
        conversation_id=conversation_id, role="user", content=payload.content.strip()
    )
    db.add(user_msg)
    db.commit()

    ai_response = get_ai_response(conversation_id, payload.content, db)

    ai_msg = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=ai_response.content,
        citations=[c.to_dict() for c in ai_response.citations],
    )
    db.add(ai_msg)
    db.commit()
    db.refresh(ai_msg)

    if not conversation.title:
        conversation.title = payload.content.strip()[:60]
        db.commit()

    return schemas.MessageOut.model_validate(ai_msg)


@router.get("/{conversation_id}/messages/", response_model=list[schemas.MessageOut])
def get_messages(
    conversation_id: int, db: Session = Depends(get_db)
) -> list[schemas.MessageOut]:
    conversation = (
        db.query(Conversation).filter(Conversation.id == conversation_id).first()
    )
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
        .all()
    )
    return [schemas.MessageOut.model_validate(m) for m in messages]
