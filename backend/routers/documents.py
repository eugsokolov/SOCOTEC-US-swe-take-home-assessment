from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Document
import schemas

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("", response_model=schemas.DocumentOut, status_code=201)
def create_document(payload: schemas.DocumentCreate, db: Session = Depends(get_db)) -> schemas.DocumentOut:
    if not payload.name.strip():
        raise HTTPException(status_code=422, detail="Document name cannot be empty")
    if not payload.content.strip():
        raise HTTPException(status_code=422, detail="Document content cannot be empty")

    doc = Document(name=payload.name.strip(), content=payload.content.strip())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return schemas.DocumentOut.model_validate(doc)


@router.get("/", response_model=list[schemas.DocumentSummary])
def list_documents(db: Session = Depends(get_db)) -> list[schemas.DocumentSummary]:
    documents = db.query(Document).order_by(Document.created_at.desc()).all()
    return [
        schemas.DocumentSummary.model_validate(d)
        for d in documents
    ]


@router.get("/{document_id}", response_model=schemas.DocumentOut)
def get_document(document_id: int, db: Session = Depends(get_db)) -> schemas.DocumentOut:
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return schemas.DocumentOut.model_validate(doc)


@router.delete("/{document_id}", status_code=204)
def delete_document(document_id: int, db: Session = Depends(get_db)) -> None:
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(doc)
    db.commit()
