"""Trains the document-type classifier used by the RPA pipeline.

A small TF-IDF + Logistic Regression model trained on synthetic labelled
document text (see training_data.py). Deliberately lightweight: it needs to
run fully offline in seconds on a laptop, not chase state-of-the-art
accuracy. Run directly to (re)train and save the model artifact:

    python -m app.ml.train_classifier
"""
from __future__ import annotations

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from app.config import CLASSIFIER_MODEL_PATH
from app.ml.training_data import generate_corpus


def build_pipeline() -> Pipeline:
    return Pipeline(
        [
            ("tfidf", TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=1)),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    )


def train(per_class: int = 80, seed: int = 42) -> Pipeline:
    corpus = generate_corpus(per_class=per_class, seed=seed)
    X = [doc.text for doc in corpus]
    y = [doc.doc_type for doc in corpus]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=seed, stratify=y
    )

    pipeline = build_pipeline()
    pipeline.fit(X_train, y_train)
    accuracy = pipeline.score(X_test, y_test)
    print(f"Held-out classification accuracy: {accuracy:.3f} (n_test={len(X_test)})")

    CLASSIFIER_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, CLASSIFIER_MODEL_PATH)
    print(f"Saved classifier to {CLASSIFIER_MODEL_PATH}")
    return pipeline


if __name__ == "__main__":
    train()
