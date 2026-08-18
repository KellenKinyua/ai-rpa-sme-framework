from app import models
from app.services import matching


def _make_merchant(db, name="Zuri Traders", currency="KES"):
    m = models.Merchant(name=name, business_type="Retail", country="Kenya", currency=currency)
    db.add(m)
    db.commit()
    db.refresh(m)
    return m


def _make_settlement(db, merchant, amount, period="2026-08", reference="PO-1001"):
    s = models.SettlementRecord(
        reference=reference, merchant_id=merchant.id, amount=amount, currency=merchant.currency, period=period
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


def test_reconcile_invoice_exact_match(db_session):
    merchant = _make_merchant(db_session)
    _make_settlement(db_session, merchant, amount=50000.0)

    decision = matching.reconcile_invoice(
        db_session, {"merchant_name": "Zuri Traders", "amount": 50000.0, "period": "2026-08"}
    )
    assert decision.status == "posted"
    assert decision.match_type == "exact"
    assert decision.variance_pct == 0.0


def test_reconcile_invoice_fuzzy_merchant_name_still_matches(db_session):
    merchant = _make_merchant(db_session, name="Zuri Traders Ltd")
    _make_settlement(db_session, merchant, amount=20000.0)

    decision = matching.reconcile_invoice(
        db_session, {"merchant_name": "Zuri Traders", "amount": 20000.0, "period": "2026-08"}
    )
    assert decision.status == "posted"


def test_reconcile_invoice_amount_mismatch_routes_to_review(db_session):
    merchant = _make_merchant(db_session)
    _make_settlement(db_session, merchant, amount=10000.0)

    decision = matching.reconcile_invoice(
        db_session, {"merchant_name": "Zuri Traders", "amount": 10800.0, "period": "2026-08"}
    )
    assert decision.status == "review"
    assert decision.match_type == "partial"
    assert decision.variance_pct == 8.0


def test_reconcile_invoice_unknown_merchant_is_blocked(db_session):
    decision = matching.reconcile_invoice(
        db_session, {"merchant_name": "Totally Unknown Corp", "amount": 1000.0, "period": "2026-08"}
    )
    assert decision.status == "blocked"
    assert decision.match_type == "none"


def test_reconcile_invoice_no_settlement_for_period_is_blocked(db_session):
    merchant = _make_merchant(db_session)
    _make_settlement(db_session, merchant, amount=10000.0, period="2026-08")

    decision = matching.reconcile_invoice(
        db_session, {"merchant_name": "Zuri Traders", "amount": 10000.0, "period": "2026-01"}
    )
    assert decision.status == "blocked"


def test_validate_national_id_all_checks_pass():
    decision = matching.validate_national_id(
        {
            "full_name": "James Mwangi",
            "id_number": "12345678",
            "date_of_expiry": "2030-01-01",
        },
        ocr_confidence=95.0,
    )
    assert decision.status == "approved"
    assert decision.risk_level == "low"
    assert decision.checks_failed == []


def test_validate_national_id_expired():
    decision = matching.validate_national_id(
        {"full_name": "James Mwangi", "id_number": "12345678", "date_of_expiry": "2020-01-01"},
        ocr_confidence=95.0,
    )
    assert decision.status in ("review", "rejected")
    assert any("expired" in f.lower() for f in decision.checks_failed)


def test_validate_national_id_missing_fields_is_high_risk():
    decision = matching.validate_national_id({}, ocr_confidence=95.0)
    assert decision.status == "rejected"
    assert decision.risk_level == "high"


def test_validate_national_id_low_ocr_confidence_forces_review():
    decision = matching.validate_national_id(
        {
            "full_name": "James Mwangi",
            "id_number": "12345678",
            "date_of_expiry": "2030-01-01",
        },
        ocr_confidence=40.0,
    )
    assert decision.status == "review"


def test_validate_business_permit_expired():
    decision = matching.validate_business_permit(
        {"business_name": "Zuri Traders", "permit_no": "SBP-1234", "valid_until": "2020-01-01"},
        ocr_confidence=95.0,
    )
    assert any("expired" in f.lower() for f in decision.checks_failed)
