from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.services.pipeline import resolve_exception

router = APIRouter(prefix="/api/kyc", tags=["kyc"])


@router.get("", response_model=list[schemas.KYCOut])
def list_kyc(db: Session = Depends(get_db)):
    return db.query(models.KYCRecord).order_by(models.KYCRecord.created_at.desc()).all()


@router.post("/{document_id}/resolve", response_model=schemas.KYCOut)
def resolve_kyc(document_id: str, body: schemas.ResolveRequest, db: Session = Depends(get_db)):
    document = db.query(models.Document).filter(models.Document.id == document_id).first()
    if document is None or document.kyc_record is None:
        raise HTTPException(404, "KYC record not found")
    resolve_exception(db, document, new_status=body.status, actor=body.actor, note=body.note)
    return document.kyc_record
