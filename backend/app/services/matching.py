"""Business-rules layer: matches extracted invoice fields against the
settlement ledger, and validates KYC documents against completeness/expiry
rules. This is the "decide" step of the pipeline -- deliberately rule-based
and inspectable rather than a black box, since an RPA system's decisions
need to be auditable.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from rapidfuzz import fuzz
from sqlalchemy.orm import Session

from app import models

EXACT_MATCH_TOLERANCE_PCT = 1.0
PARTIAL_MATCH_TOLERANCE_PCT = 6.0
MERCHANT_NAME_MATCH_THRESHOLD = 82.0

TODAY = date(2026, 8, 18)


@dataclass
class ReconciliationDecision:
    status: str  # posted | review | blocked
    match_type: str  # exact | partial | none
    settlement_record_id: str | None
    matched_amount: float | None
    variance_pct: float | None
    notes: str


def _best_merchant_match(db: Session, merchant_name: str | None) -> models.Merchant | None:
    if not merchant_name:
        return None
    merchants = db.query(models.Merchant).all()
    best, best_score = None, 0.0
    for m in merchants:
        score = fuzz.token_sort_ratio(merchant_name, m.name)
        if score > best_score:
            best, best_score = m, score
    if best_score >= MERCHANT_NAME_MATCH_THRESHOLD:
        return best
    return None


def reconcile_invoice(db: Session, fields: dict) -> ReconciliationDecision:
    merchant_name = fields.get("merchant_name")
    amount = fields.get("amount")
    period = fields.get("period")

    merchant = _best_merchant_match(db, merchant_name)
    if merchant is None:
        return ReconciliationDecision(
            status="blocked",
            match_type="none",
            settlement_record_id=None,
            matched_amount=None,
            variance_pct=None,
            notes=f"No merchant on file matching '{merchant_name}'",
        )

    settlement = (
        db.query(models.SettlementRecord)
        .filter(
            models.SettlementRecord.merchant_id == merchant.id,
            models.SettlementRecord.period == period,
        )
        .first()
    )
    if settlement is None or amount is None:
        return ReconciliationDecision(
            status="blocked",
            match_type="none",
            settlement_record_id=None,
            matched_amount=None,
            variance_pct=None,
            notes="No matching settlement/PO reference found for this period",
        )

    variance_pct = round(abs(amount - settlement.amount) / settlement.amount * 100, 2)

    if variance_pct <= EXACT_MATCH_TOLERANCE_PCT:
        return ReconciliationDecision(
            status="posted",
            match_type="exact",
            settlement_record_id=settlement.id,
            matched_amount=settlement.amount,
            variance_pct=variance_pct,
            notes=f"Matched {settlement.reference}, exact",
        )
    if variance_pct <= PARTIAL_MATCH_TOLERANCE_PCT:
        return ReconciliationDecision(
            status="review",
            match_type="partial",
            settlement_record_id=settlement.id,
            matched_amount=settlement.amount,
            variance_pct=variance_pct,
            notes=f"Matched {settlement.reference}, amount differs by {variance_pct}%",
        )
    return ReconciliationDecision(
        status="review",
        match_type="partial",
        settlement_record_id=settlement.id,
        matched_amount=settlement.amount,
        variance_pct=variance_pct,
        notes=f"Amount mismatch: {amount:,.0f} vs {settlement.amount:,.0f} ({variance_pct}%)",
    )


@dataclass
class KYCDecision:
    status: str  # approved | review | rejected
    risk_level: str  # low | medium | high
    checks_passed: list[str] = field(default_factory=list)
    checks_failed: list[str] = field(default_factory=list)
    notes: str = ""


def _parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def validate_national_id(fields: dict, ocr_confidence: float) -> KYCDecision:
    passed, failed = [], []

    if fields.get("full_name"):
        passed.append("Full name present")
    else:
        failed.append("Full name missing or unreadable")

    if fields.get("id_number") and len(fields["id_number"]) >= 6:
        passed.append("ID number present and well-formed")
    else:
        failed.append("ID number missing or malformed")

    expiry = _parse_date(fields.get("date_of_expiry"))
    if expiry is None:
        failed.append("Expiry date unreadable — manual check needed")
    elif expiry < TODAY:
        failed.append("ID has expired")
    else:
        passed.append("Not expired")

    if ocr_confidence < 70:
        failed.append(f"Low OCR confidence ({ocr_confidence:.0f}%)")

    return _decide_kyc(passed, failed)


def validate_business_permit(fields: dict, ocr_confidence: float) -> KYCDecision:
    passed, failed = [], []

    if fields.get("business_name"):
        passed.append("Business name present")
    else:
        failed.append("Business name missing")

    if fields.get("permit_no"):
        passed.append("Permit number present")
    else:
        failed.append("Permit number missing")

    valid_until = _parse_date(fields.get("valid_until"))
    if valid_until is None:
        failed.append("Expiry date unreadable — manual check needed")
    elif valid_until < TODAY:
        failed.append("Permit has expired")
    else:
        passed.append("Not expired")

    if ocr_confidence < 70:
        failed.append(f"Low OCR confidence ({ocr_confidence:.0f}%)")

    return _decide_kyc(passed, failed)


def _decide_kyc(passed: list[str], failed: list[str]) -> KYCDecision:
    critical_failures = [f for f in failed if "missing" in f.lower() or "expired" in f.lower()]
    soft_failures = [f for f in failed if f not in critical_failures]

    if not failed:
        status, risk = "approved", "low"
    elif critical_failures and len(critical_failures) >= 2:
        status, risk = "rejected", "high"
    elif critical_failures:
        status, risk = "review", "high"
    elif soft_failures:
        status, risk = "review", "medium"
    else:
        status, risk = "approved", "low"

    notes = "; ".join(failed) if failed else "All checks passed"
    return KYCDecision(
        status=status, risk_level=risk, checks_passed=passed, checks_failed=failed, notes=notes
    )
