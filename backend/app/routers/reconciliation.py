from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.services.pipeline import resolve_exception

router = APIRouter(prefix="/api/reconciliation", tags=["reconciliation"])


@router.get("", response_model=list[schemas.ReconciliationOut])
def list_reconciliation(db: Session = Depends(get_db)):
    return (
        db.query(models.ReconciliationRecord)
        .order_by(models.ReconciliationRecord.created_at.desc())
        .all()
    )


@router.post("/{document_id}/resolve", response_model=schemas.ReconciliationOut)
def resolve_reconciliation(
    document_id: str, body: schemas.ResolveRequest, db: Session = Depends(get_db)
):
    document = db.query(models.Document).filter(models.Document.id == document_id).first()
    if document is None or document.reconciliation is None:
        raise HTTPException(404, "Reconciliation record not found")
    resolve_exception(db, document, new_status=body.status, actor=body.actor, note=body.note)
    return document.reconciliation
