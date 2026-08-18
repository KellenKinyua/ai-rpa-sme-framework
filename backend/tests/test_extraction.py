from app.ml.training_data import generate_corpus
from app.services.extraction import extract_fields


def _matches(expected, got) -> bool:
    if isinstance(expected, float):
        return isinstance(got, (int, float)) and abs(got - expected) < 0.01
    return str(got) == str(expected)


def test_extraction_matches_ground_truth_across_corpus():
    corpus = generate_corpus(per_class=15, seed=99)
    total_fields = 0
    mismatches = []

    for doc in corpus:
        extracted = extract_fields(doc.doc_type, doc.text)
        for key, expected in doc.fields.items():
            total_fields += 1
            got = extracted.get(key)
            if not _matches(expected, got):
                mismatches.append((doc.doc_type, key, expected, got))

    assert total_fields > 0
    assert mismatches == [], f"{len(mismatches)}/{total_fields} field mismatches: {mismatches[:5]}"


def test_extract_fields_unknown_doc_type_returns_empty():
    assert extract_fields("unknown", "some random text") == {}


def test_extract_invoice_handles_missing_fields_gracefully():
    fields = extract_fields("invoice", "This is not a real invoice at all.")
    assert fields["invoice_reference"] is None
    assert fields["amount"] is None
