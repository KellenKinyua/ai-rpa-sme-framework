"""Integration tests that exercise the *real* pipeline end to end: a PNG is
rendered on disk, and actual local Tesseract OCR runs against it -- nothing
here is mocked. This is the test that proves the "AI-driven" part of the
system genuinely works offline.
"""
from app import models
from app.config import UPLOAD_DIR
from app.ml.training_data import render_invoice, render_national_id
from app.services.pipeline import process_document, resolve_exception
from seed.generate_documents import save_document_image


def _upload_and_process(db, doc_type, text, ground_truth, filename):
    path = UPLOAD_DIR / filename
    save_document_image(text, str(path))
    document = models.Document(filename=filename, file_path=str(path))
    db.add(document)
    db.commit()
    db.refresh(document)
    return process_document(db, document, ground_truth=ground_truth)


def test_pipeline_processes_clean_invoice_end_to_end(db_session):
    merchant = models.Merchant(name="Zuri Traders", business_type="Retail", country="Kenya", currency="KES")
    db_session.add(merchant)
    db_session.commit()
    db_session.refresh(merchant)

    settlement = models.SettlementRecord(
        reference="PO-9001", merchant_id=merchant.id, amount=42000.0, currency="KES", period="2026-08"
    )
    db_session.add(settlement)
    db_session.commit()

    fields = {
        "invoice_reference": "INV-2026-9001",
        "merchant_name": "Zuri Traders",
        "amount": 42000.0,
        "currency": "KES",
        "date": "2026-08-10",
        "period": "2026-08",
    }
    text = render_invoice(fields)
    document = _upload_and_process(db_session, "invoice", text, fields, "test_inv.png")

    assert document.doc_type == "invoice"
    assert document.status == "auto_approved"
    assert document.ocr_confidence > 50
    assert document.extraction_accuracy == 100.0
    assert document.reconciliation is not None
    assert document.reconciliation.match_type == "exact"
    assert document.resolved_at is not None


def test_pipeline_flags_unmatched_invoice_for_review(db_session):
    fields = {
        "invoice_reference": "INV-2026-9002",
        "merchant_name": "No Such Merchant Ltd",
        "amount": 5000.0,
        "currency": "KES",
        "date": "2026-08-10",
        "period": "2026-08",
    }
    text = render_invoice(fields)
    document = _upload_and_process(db_session, "invoice", text, fields, "test_inv2.png")

    assert document.status == "blocked"
    assert document.resolved_at is None


def test_pipeline_processes_national_id_end_to_end(db_session):
    fields = {
        "full_name": "Amina Wanjiru",
        "id_number": "38412345",
        "date_of_birth": "1990-01-01",
        "date_of_issue": "2022-01-01",
        "date_of_expiry": "2032-01-01",
    }
    text = render_national_id(fields)
    document = _upload_and_process(db_session, "national_id", text, fields, "test_id.png")

    assert document.doc_type == "national_id"
    assert document.status == "auto_approved"
    assert document.kyc_record is not None
    assert document.kyc_record.status == "approved"


def test_resolve_exception_marks_document_resolved(db_session):
    fields = {
        "invoice_reference": "INV-2026-9003",
        "merchant_name": "No Such Merchant Ltd",
        "amount": 5000.0,
        "currency": "KES",
        "date": "2026-08-10",
        "period": "2026-08",
    }
    text = render_invoice(fields)
    document = _upload_and_process(db_session, "invoice", text, fields, "test_inv3.png")
    assert document.status == "blocked"

    resolved = resolve_exception(db_session, document, new_status="posted", actor="ops.tester", note="Manually verified")
    assert resolved.status == "resolved"
    assert resolved.resolved_at is not None
    assert resolved.reconciliation.status == "posted"
    assert resolved.reconciliation.notes.endswith("Manually verified")
