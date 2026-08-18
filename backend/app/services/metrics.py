"""Computes the dashboard KPIs directly from the database -- no hard-coded
demo numbers. Every figure here traces back to a real row: an OCR run, a
reconciliation decision, or a resolved exception.

Metric definitions map onto the thesis's Table 3.1 (Key Variables and
Measurement Metrics):
    - Process Efficiency  -> avg. turnaround
    - Cost Reduction      -> staff-hours saved / KES saved
    - Accuracy            -> extraction accuracy vs. ground truth
    - (Automation rate is this framework's own operationalisation of
       "straight-through processing", a standard RPA metric.)
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app import models
from app.config import MANUAL_BASELINE_ERROR_RATE, MANUAL_BASELINE_MINUTES, STAFF_HOURLY_COST_KES

WORKFLOW_DOC_TYPES = {
    "invoice": ["invoice"],
    "kyc": ["national_id", "business_permit"],
}


def _resolved_documents(db: Session) -> list[models.Document]:
    return (
        db.query(models.Document)
        .filter(models.Document.resolved_at.isnot(None))
        .all()
    )


def _turnaround_minutes(doc: models.Document) -> float:
    created = doc.created_at
    resolved = doc.resolved_at
    if created.tzinfo is None:
        created = created.replace(tzinfo=resolved.tzinfo) if resolved.tzinfo else created
    if resolved.tzinfo is None and created.tzinfo is not None:
        resolved = resolved.replace(tzinfo=created.tzinfo)
    return max(0.01, (resolved - created).total_seconds() / 60.0)


def _workflow_for_doc_type(doc_type: str) -> str | None:
    for workflow, types in WORKFLOW_DOC_TYPES.items():
        if doc_type in types:
            return workflow
    return None


def compute_kpis(db: Session) -> list[dict]:
    resolved = _resolved_documents(db)
    all_processed = (
        db.query(models.Document).filter(models.Document.status != "processing").all()
    )

    kpis: list[dict] = []

    if resolved:
        avg_turnaround = sum(_turnaround_minutes(d) for d in resolved) / len(resolved)
        weighted_baseline = sum(
            MANUAL_BASELINE_MINUTES.get(_workflow_for_doc_type(d.doc_type), 25.0)
            for d in resolved
        ) / len(resolved)
        pct = round((1 - avg_turnaround / weighted_baseline) * 100)
    else:
        avg_turnaround = 0.0
        weighted_baseline = sum(MANUAL_BASELINE_MINUTES.values()) / len(MANUAL_BASELINE_MINUTES)
        pct = 0

    kpis.append(
        {
            "label": "Avg. turnaround",
            "value": round(avg_turnaround, 1),
            "unit": "min",
            "delta_label": f"↓ {pct}% vs. manual ({weighted_baseline:.0f} min)" if resolved else "No resolved documents yet",
            "delta_direction": "good" if pct > 0 else "warn",
        }
    )

    total = len(all_processed)
    auto = len([d for d in all_processed if d.status == "auto_approved"])
    automation_rate = round(auto / total * 100, 1) if total else 0.0
    kpis.append(
        {
            "label": "Automation rate",
            "value": automation_rate,
            "unit": "%",
            "delta_label": f"{auto} of {total} documents, zero human touch" if total else "No documents processed yet",
            "delta_direction": "good" if automation_rate >= 50 else "warn",
        }
    )

    accuracy_scores = [d.extraction_accuracy for d in all_processed if d.extraction_accuracy is not None]
    accuracy = round(sum(accuracy_scores) / len(accuracy_scores), 1) if accuracy_scores else None
    baseline_accuracy = round((1 - MANUAL_BASELINE_ERROR_RATE) * 100, 1)
    kpis.append(
        {
            "label": "Process accuracy",
            "value": accuracy if accuracy is not None else 0.0,
            "unit": "%",
            "delta_label": (
                f"↑ {accuracy - baseline_accuracy:.0f} pts vs. manual baseline ({baseline_accuracy:.0f}%)"
                if accuracy is not None
                else "No ground-truth-scored documents yet"
            ),
            "delta_direction": "good" if (accuracy or 0) >= baseline_accuracy else "warn",
        }
    )

    minutes_saved_total = 0.0
    for d in resolved:
        workflow = _workflow_for_doc_type(d.doc_type)
        baseline = MANUAL_BASELINE_MINUTES.get(workflow, 25.0)
        minutes_saved_total += max(0.0, baseline - _turnaround_minutes(d))

    cost_saved_kes = minutes_saved_total / 60.0 * STAFF_HOURLY_COST_KES
    kpis.append(
        {
            "label": "Cost saved",
            "value": round(cost_saved_kes / 1000, 1),
            "unit": "K KES",
            "delta_label": f"≈ KES {cost_saved_kes:,.0f} this period" if resolved else "No resolved documents yet",
            "delta_direction": "good",
        }
    )

    kpis.append(
        {
            "label": "Staff hours redeployed",
            "value": round(minutes_saved_total / 60.0, 1),
            "unit": "hrs",
            "delta_label": "to exception review & strategic work",
            "delta_direction": "warn",
        }
    )

    return kpis


def compute_workflow_comparison(db: Session) -> list[dict]:
    comparisons = []
    for workflow, doc_types in WORKFLOW_DOC_TYPES.items():
        docs = [
            d
            for d in _resolved_documents(db)
            if d.doc_type in doc_types
        ]
        baseline = MANUAL_BASELINE_MINUTES[workflow]
        if docs:
            avg = sum(_turnaround_minutes(d) for d in docs) / len(docs)
        else:
            avg = None
        comparisons.append(
            {
                "label": "Invoice reconciliation" if workflow == "invoice" else "KYC verification",
                "manual_minutes": baseline,
                "automated_minutes": round(avg, 2) if avg is not None else None,
                "reduction_pct": round((1 - avg / baseline) * 100) if avg is not None else None,
            }
        )

    # Error rate here means "the bot misread the document" (an OCR/extraction
    # mistake vs. known ground truth), not "the transaction needed a human
    # look" -- a merchant genuinely quoting the wrong amount and getting
    # routed to review is the system working as designed, not an error.
    accuracy_docs = [d.extraction_accuracy for d in _resolved_documents(db) if d.extraction_accuracy is not None]
    if accuracy_docs:
        automated_error_rate = round(100 - sum(accuracy_docs) / len(accuracy_docs), 1)
    else:
        automated_error_rate = None

    comparisons.append(
        {
            "label": "Data entry error rate",
            "manual_pct": round(MANUAL_BASELINE_ERROR_RATE * 100, 1),
            "automated_pct": automated_error_rate,
            "reduction_pct": (
                round((1 - automated_error_rate / (MANUAL_BASELINE_ERROR_RATE * 100)) * 100)
                if automated_error_rate is not None
                else None
            ),
        }
    )
    return comparisons


def compute_exception_queue(db: Session, limit: int = 10) -> list[dict]:
    docs = (
        db.query(models.Document)
        .filter(models.Document.status.in_(["needs_review", "blocked"]))
        .order_by(models.Document.created_at.desc())
        .limit(limit)
        .all()
    )
    items = []
    for d in docs:
        reference = None
        summary = None
        if d.reconciliation:
            reference = d.reconciliation.invoice_reference
            summary = d.reconciliation.notes
        elif d.kyc_record:
            reference = d.kyc_record.applicant_name
            summary = d.kyc_record.notes
        items.append(
            {
                "document_id": d.id,
                "reference": reference or d.filename,
                "summary": summary or "Pending classification",
                "status": d.status,
            }
        )
    return items


PIPELINE_STEPS = [
    {"n": "01", "title": "Upload", "detail": "PDF / image"},
    {"n": "02", "title": "OCR extract", "detail": "Tesseract, local"},
    {"n": "03", "title": "Classify", "detail": "Invoice / ID / permit / waybill"},
    {"n": "04", "title": "Field extraction", "detail": "Amount, date, vendor, ID#"},
    {"n": "05", "title": "Validate & match", "detail": "Rules engine, ledger match"},
    {"n": "06", "title": "Decide", "detail": "Auto-approve or route"},
    {"n": "07", "title": "Audit log", "detail": "Immutable trail"},
]
