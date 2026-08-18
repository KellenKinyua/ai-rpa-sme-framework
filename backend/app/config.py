import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("RPA_DATA_DIR", BASE_DIR / "data"))
UPLOAD_DIR = DATA_DIR / "uploads"
DB_PATH = DATA_DIR / "app.db"
DATABASE_URL = os.environ.get("RPA_DATABASE_URL", f"sqlite:///{DB_PATH}")

ML_ARTIFACTS_DIR = Path(__file__).resolve().parent / "ml" / "artifacts"
CLASSIFIER_MODEL_PATH = ML_ARTIFACTS_DIR / "classifier.joblib"

# Manual-process baselines used to compute "before RPA" comparisons for the
# dashboard. These are illustrative figures grounded in the ranges cited in
# the thesis literature review (Ch.2) for manual back-office processing.
MANUAL_BASELINE_MINUTES = {
    "invoice": 22.0,
    "kyc": 35.0,
}
MANUAL_BASELINE_ERROR_RATE = 0.18  # 18% manual error rate baseline
STAFF_HOURLY_COST_KES = 350.0

DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ML_ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
