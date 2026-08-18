from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import metrics

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("")
def get_dashboard(db: Session = Depends(get_db)):
    return {
        "kpis": metrics.compute_kpis(db),
        "workflow_comparison": metrics.compute_workflow_comparison(db),
        "exception_queue": metrics.compute_exception_queue(db),
        "pipeline_steps": metrics.PIPELINE_STEPS,
    }
