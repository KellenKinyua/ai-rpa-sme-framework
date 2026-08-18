from datetime import datetime, timedelta, timezone

from app import models
from app.services import metrics


def _doc(db, doc_type, status, created_minutes_ago, resolved_minutes_ago=None, accuracy=None):
    now = datetime.now(timezone.utc)
    created_at = now - timedelta(minutes=created_minutes_ago)
    resolved_at = now - timedelta(minutes=resolved_minutes_ago) if resolved_minutes_ago is not None else None
    d = models.Document(
        filename=f"{doc_type}.png",
        file_path="/dev/null",
        doc_type=doc_type,
        status=status,
        created_at=created_at,
        processed_at=created_at,
        resolved_at=resolved_at,
        extraction_accuracy=accuracy,
        extracted_fields={},
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    return d


def test_compute_kpis_with_no_data_returns_zeros(db_session):
    kpis = metrics.compute_kpis(db_session)
    by_label = {k["label"]: k for k in kpis}
    assert by_label["Avg. turnaround"]["value"] == 0.0
    assert by_label["Automation rate"]["value"] == 0.0


def test_automation_rate_counts_only_auto_approved(db_session):
    _doc(db_session, "invoice", "auto_approved", created_minutes_ago=5, resolved_minutes_ago=4.9)
    _doc(db_session, "invoice", "auto_approved", created_minutes_ago=5, resolved_minutes_ago=4.9)
    _doc(db_session, "invoice", "resolved", created_minutes_ago=20, resolved_minutes_ago=5)

    kpis = metrics.compute_kpis(db_session)
    by_label = {k["label"]: k for k in kpis}
    assert by_label["Automation rate"]["value"] == round(2 / 3 * 100, 1)


def test_turnaround_uses_resolved_at_not_processed_at(db_session):
    # A document takes 10 minutes from creation to resolution.
    _doc(db_session, "invoice", "auto_approved", created_minutes_ago=10, resolved_minutes_ago=0)

    kpis = metrics.compute_kpis(db_session)
    by_label = {k["label"]: k for k in kpis}
    assert by_label["Avg. turnaround"]["value"] == 10.0


def test_open_exceptions_excluded_from_turnaround(db_session):
    _doc(db_session, "invoice", "needs_review", created_minutes_ago=60, resolved_minutes_ago=None)

    kpis = metrics.compute_kpis(db_session)
    by_label = {k["label"]: k for k in kpis}
    # No resolved documents -> turnaround is reported as 0 / "no data" rather
    # than including a still-open exception's elapsed wait time.
    assert by_label["Avg. turnaround"]["value"] == 0.0


def test_process_accuracy_averages_ground_truth_scores(db_session):
    _doc(db_session, "invoice", "auto_approved", created_minutes_ago=5, resolved_minutes_ago=4, accuracy=100.0)
    _doc(db_session, "invoice", "auto_approved", created_minutes_ago=5, resolved_minutes_ago=4, accuracy=80.0)

    kpis = metrics.compute_kpis(db_session)
    by_label = {k["label"]: k for k in kpis}
    assert by_label["Process accuracy"]["value"] == 90.0


def test_exception_queue_only_returns_open_items(db_session):
    _doc(db_session, "invoice", "needs_review", created_minutes_ago=10)
    _doc(db_session, "invoice", "blocked", created_minutes_ago=5)
    _doc(db_session, "invoice", "auto_approved", created_minutes_ago=5, resolved_minutes_ago=4)
    _doc(db_session, "invoice", "resolved", created_minutes_ago=30, resolved_minutes_ago=10)

    queue = metrics.compute_exception_queue(db_session)
    assert len(queue) == 2
    assert {item["status"] for item in queue} == {"needs_review", "blocked"}


def test_workflow_comparison_separates_invoice_and_kyc(db_session):
    _doc(db_session, "invoice", "auto_approved", created_minutes_ago=2, resolved_minutes_ago=1)
    _doc(db_session, "national_id", "auto_approved", created_minutes_ago=3, resolved_minutes_ago=1)

    comparison = metrics.compute_workflow_comparison(db_session)
    labels = {c["label"] for c in comparison}
    assert "Invoice reconciliation" in labels
    assert "KYC verification" in labels
