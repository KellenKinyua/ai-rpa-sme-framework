from app.ml.training_data import generate_corpus
from app.services.classifier import classify


def test_classifier_predicts_correct_type_for_held_out_samples():
    corpus = generate_corpus(per_class=20, seed=123)  # different seed from training
    correct = 0
    for doc in corpus:
        result = classify(doc.text)
        if result.doc_type == doc.doc_type:
            correct += 1
    accuracy = correct / len(corpus)
    assert accuracy >= 0.95, f"classifier accuracy too low: {accuracy:.2%}"


def test_classify_empty_text_returns_unknown():
    result = classify("")
    assert result.doc_type == "unknown"
    assert result.confidence == 0.0


def test_classify_returns_confidence_in_valid_range():
    result = classify("Invoice No: INV-2026-0001 Merchant: Acme Amount Due: KES 1,000.00")
    assert 0.0 <= result.confidence <= 100.0
