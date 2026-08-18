from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/api/merchants", tags=["merchants"])


@router.get("", response_model=list[schemas.MerchantOut])
def list_merchants(db: Session = Depends(get_db)):
    return db.query(models.Merchant).order_by(models.Merchant.name).all()
