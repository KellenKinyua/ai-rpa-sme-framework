"""Orchestrates the end-to-end document-processing pipeline:

    upload -> OCR -> classify -> extract fields -> validate/match -> decide -> audit log

This is the "RPA bot" at the center of the framework. Every step's output is
persisted so a defense panel or business owner can inspect exactly why the
system made a given decision.
"""
from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app import models
from app.services import matching
from app.services.classifier import classify
from app.services.extraction import extract_fields
from app.services.ocr import run_ocr

CLASSIFICATION_CONFIDENCE_THRESHOLD = 75.0
OCR_CONFIDENCE_THRESHOLD = 65.0


def _log(db: Session, document_id: str, actor: str, event: str, reference: str | None = None):
    db.add(
        models.AuditLogEntry(
            document_id=document_id, actor=actor, event=event, reference=reference
        )
    )


def _score_extraction_accuracy(extracted: dict, ground_truth: dict | None) -> float | None:
    if not ground_truth:
        return None
    if not ground_truth:
        return None
    total = len(ground_truth)
    if total == 0:
        return None
    correct = 0
    for key, expected in ground_truth.items():
        got = extracted.get(key)
        if isinstance(expected, float):
            ok = isinstance(got, (int, float)) and abs(got - expected) < 0.01
        else:
            ok = str(got) == str(expected)
        if ok:
            correct += 1
    return round(correct / total * 100, 1)


def process_document(
    db: Session,
    document: models.Document,
    ground_truth: dict | None = None,
) -> models.Document:
    """Runs the full pipeline against an already-created Document row (whose
    file has been saved to disk) and updates it in place."""

    _log(db, document.id, "system", "Document received", document.filename)

    ocr_result = run_ocr(document.file_path)
    document.ocr_text = ocr_result.text
    document.ocr_confidence = ocr_result.confidence
    _log(
        db,
        document.id,
        "ocr_engine",
        f"OCR extraction complete ({ocr_result.confidence:.0f}% confidence)",
        document.filename,
    )

    classification = classify(ocr_result.text)
    document.doc_type = classification.doc_type
    document.classification_confidence = classification.confidence
    _log(
        db,
        document.id,
        "system",
        f"Classified as {classification.doc_type} ({classification.confidence:.0f}% confidence)",
        document.filename,
    )

    fields = extract_fields(classification.doc_type, ocr_result.text)
    document.extracted_fields = fields
    document.extraction_accuracy = _score_extraction_accuracy(fields, ground_truth)

    low_confidence = (
        classification.confidence < CLASSIFICATION_CONFIDENCE_THRESHOLD
        or ocr_result.confidence < OCR_CONFIDENCE_THRESHOLD
    )

    if classification.doc_type == "invoice":
        decision = matching.reconcile_invoice(db, fields)
        status = "needs_review" if low_confidence and decision.status == "posted" else decision.status
        status_map = {"posted": "auto_approved", "review": "needs_review", "blocked": "blocked"}
        document.status = status_map.get(status, "needs_review")

        record = models.ReconciliationRecord(
            document_id=document.id,
            settlement_record_id=decision.settlement_record_id,
            invoice_reference=fields.get("invoice_reference"),
            merchant_name=fields.get("merchant_name"),
            extracted_amount=fields.get("amount"),
            matched_amount=decision.matched_amount,
            currency=fields.get("currency"),
            match_type=decision.match_type,
            variance_pct=decision.variance_pct,
            status=status,
            notes=decision.notes,
        )
        db.add(record)
        _log(db, document.id, "system", decision.notes, fields.get("invoice_reference"))

    elif classification.doc_type in ("national_id", "business_permit"):
        validator = (
            matching.validate_national_id
            if classification.doc_type == "national_id"
            else matching.validate_business_permit
        )
        decision = validator(fields, ocr_result.confidence)
        if low_confidence and decision.status == "approved":
            decision.status = "review"

        status_map = {"approved": "auto_approved", "review": "needs_review", "rejected": "blocked"}
        document.status = status_map.get(decision.status, "needs_review")

        merchant = None
        if classification.doc_type == "business_permit" and fields.get("business_name"):
            merchant = matching._best_merchant_match(db, fields.get("business_name"))

        record = models.KYCRecord(
            document_id=document.id,
            merchant_id=merchant.id if merchant else None,
            applicant_name=fields.get("full_name") or fields.get("owner"),
            doc_subtype=classification.doc_type,
            checks_passed=decision.checks_passed,
            checks_failed=decision.checks_failed,
            risk_level=decision.risk_level,
            status=decision.status,
            notes=decision.notes,
        )
        db.add(record)
        _log(db, document.id, "system", decision.notes, document.filename)

    elif classification.doc_type == "waybill":
        required = ["waybill_no", "origin", "destination", "weight_kg"]
        complete = all(fields.get(k) for k in required)
        document.status = "auto_approved" if (complete and not low_confidence) else "needs_review"
        note = "All fields verified" if complete else "Incomplete waybill fields extracted"
        _log(db, document.id, "system", note, fields.get("waybill_no"))

    else:
        document.status = "needs_review"
        _log(db, document.id, "system", "Could not classify document type", document.filename)

    document.processed_at = datetime.now(timezone.utc)
    created_at = document.created_at
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    document.processing_seconds = max(
        0.1, (document.processed_at - created_at).total_seconds()
    )
    if document.status == "auto_approved":
        document.resolved_at = document.processed_at

    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def resolve_exception(
    db: Session,
    document: models.Document,
    new_status: str,
    actor: str,
    note: str | None = None,
) -> models.Document:
    """Closes out a needs_review/blocked document after a human has looked
    at it -- the 'employee redeployed to exception handling' step from the
    thesis's back-office workflow."""

    document.status = "resolved"
    document.resolved_at = datetime.now(timezone.utc)

    resolution_note = note or f"Resolved by {actor}"
    if document.reconciliation is not None:
        document.reconciliation.status = new_status
        document.reconciliation.notes = f"{document.reconciliation.notes} — {resolution_note}"
    if document.kyc_record is not None:
        document.kyc_record.status = new_status
        document.kyc_record.notes = f"{document.kyc_record.notes} — {resolution_note}"

    _log(
        db,
        document.id,
        actor,
        f"Manually resolved exception, marked {new_status}" + (f" — {note}" if note else ""),
        document.filename,
    )

    db.add(document)
    db.commit()
    db.refresh(document)
    return document
