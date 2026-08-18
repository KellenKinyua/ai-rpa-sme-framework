from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/api/audit", tags=["audit"])


@router.get("", response_model=list[schemas.AuditLogOut])
def list_audit_log(limit: int = 100, db: Session = Depends(get_db)):
    return (
        db.query(models.AuditLogEntry)
        .order_by(models.AuditLogEntry.timestamp.desc())
        .limit(limit)
        .all()
    )
