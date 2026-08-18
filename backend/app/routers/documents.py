import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app import models, schemas
from app.config import UPLOAD_DIR
from app.database import get_db
from app.services.pipeline import process_document

router = APIRouter(prefix="/api/documents", tags=["documents"])

ALLOWED_SUFFIXES = {".pdf", ".png", ".jpg", ".jpeg"}


@router.post("", response_model=schemas.DocumentOut)
def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    suffix = Path(file.filename).suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(400, f"Unsupported file type '{suffix}'. Allowed: PDF, PNG, JPG.")

    stored_name = f"{uuid.uuid4().hex[:10]}{suffix}"
    dest_path = UPLOAD_DIR / stored_name
    with dest_path.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    document = models.Document(filename=file.filename, file_path=str(dest_path))
    db.add(document)
    db.commit()
    db.refresh(document)

    document = process_document(db, document)
    return document


@router.get("", response_model=list[schemas.DocumentOut])
def list_documents(limit: int = 50, db: Session = Depends(get_db)):
    return (
        db.query(models.Document)
        .order_by(models.Document.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/{document_id}", response_model=schemas.DocumentOut)
def get_document(document_id: str, db: Session = Depends(get_db)):
    document = db.query(models.Document).filter(models.Document.id == document_id).first()
    if document is None:
        raise HTTPException(404, "Document not found")
    return document
