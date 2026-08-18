"""Document classification service.

Loads the trained TF-IDF + Logistic Regression model (app/ml/) and exposes a
single classify() call used by the pipeline. If the model artifact hasn't
been trained yet, it is trained on first use so the app works out of the box.
"""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import joblib

from app.config import CLASSIFIER_MODEL_PATH


@dataclass
class ClassificationResult:
    doc_type: str
    confidence: float  # 0-100


@lru_cache(maxsize=1)
def _get_model():
    if not CLASSIFIER_MODEL_PATH.exists():
        from app.ml.train_classifier import train

        return train()
    return joblib.load(CLASSIFIER_MODEL_PATH)


def classify(text: str) -> ClassificationResult:
    text = (text or "").strip()
    if not text:
        return ClassificationResult(doc_type="unknown", confidence=0.0)

    model = _get_model()
    proba = model.predict_proba([text])[0]
    classes = model.classes_
    best_idx = proba.argmax()
    return ClassificationResult(
        doc_type=str(classes[best_idx]), confidence=round(float(proba[best_idx]) * 100, 1)
    )
