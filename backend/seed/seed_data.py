"""Seeds the database with a realistic day of activity for a fictional
pan-African merchant payments platform, "Zola Pay" -- modelled on the
business shape of firms like Cellulant or Flutterwave (merchant collections
& payouts across multiple African markets), per the thesis's fintech/
logistics scope.

For every generated document, a real PNG is rendered and pushed through the
*actual* OCR -> classify -> extract -> match pipeline (app.services.pipeline)
-- nothing on the dashboard is hard-coded. Settlement ledger records are
created first so invoice-matching scenarios (exact / mismatch / no-match)
can be deliberately engineered, the same way a real reconciliation test
suite would be built.

Run with:
    python -m seed.seed_data
"""
from __future__ import annotations

import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import models
from app.config import UPLOAD_DIR
from app.database import Base, SessionLocal, engine
from app.ml.training_data import (
    FIRST_NAMES,
    LAST_NAMES,
    MERCHANTS,
    TRADES,
    ORIGINS,
    DESTINATIONS,
    render_business_permit,
    render_invoice,
    render_national_id,
    render_waybill,
    _pad,
)
from app.services.pipeline import process_document, resolve_exception
from seed.generate_documents import save_document_image

SEED = 20260818
OPS_ACTORS = ["ops.mwangi", "ops.wanjiru", "ops.otieno", "ops.achieng"]


def reset_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    for f in UPLOAD_DIR.glob("*"):
        f.unlink()


def _backdate(document: models.Document, created_at, processed_at, resolved_at=None):
    document.created_at = created_at
    document.processed_at = processed_at
    document.processing_seconds = max(0.1, (processed_at - created_at).total_seconds())
    document.resolved_at = resolved_at


def _save_and_process(db, rng, filename, text, doc_type, ground_truth, degrade=False):
    stored_name = f"seed_{doc_type}_{rng.randint(100000, 999999)}.png"
    path = UPLOAD_DIR / stored_name
    save_document_image(text, str(path), degrade=degrade, rng=rng)

    document = models.Document(filename=filename, file_path=str(path))
    db.add(document)
    db.commit()
    db.refresh(document)

    return process_document(db, document, ground_truth=ground_truth)


def seed(now: datetime | None = None):
    rng = random.Random(SEED)
    reset_db()
    db = SessionLocal()
    now = now or datetime.now(timezone.utc)

    print("Creating merchants...")
    merchants: dict[str, models.Merchant] = {}
    for name, biz_type, country, currency in MERCHANTS:
        m = models.Merchant(
            name=name,
            business_type=biz_type,
            country=country,
            currency=currency,
            risk_level="low",
            onboarded_at=now - timedelta(days=rng.randint(60, 540)),
        )
        db.add(m)
        merchants[name] = m
    db.commit()

    print("Creating settlement ledger records...")
    settlement_periods = ["2026-06", "2026-07", "2026-08"]
    settlements: list[models.SettlementRecord] = []
    ref_seq = 1180
    for name, m in merchants.items():
        for period in settlement_periods:
            if rng.random() < 0.15:
                continue  # some merchant/period combos deliberately have no settlement
            ref_seq += 1
            amount = round(rng.uniform(4000, 170000), 2)
            record = models.SettlementRecord(
                reference=f"PO-{ref_seq}",
                merchant_id=m.id,
                amount=amount,
                currency=m.currency,
                period=period,
            )
            db.add(record)
            settlements.append(record)
    db.commit()

    open_exceptions_target = 7
    open_exceptions = 0
    resolved_exceptions = 0
    invoice_seq = 400

    def _process_and_schedule(filename, text, doc_type, ground_truth, degrade, arrival_minutes_ago, will_leave_open):
        nonlocal open_exceptions, resolved_exceptions
        document = _save_and_process(db, rng, filename, text, doc_type, ground_truth, degrade=degrade)

        created_at = now - timedelta(minutes=arrival_minutes_ago)
        processed_at = created_at + timedelta(seconds=rng.uniform(2, 40))

        resolved_at = None
        if document.status == "auto_approved":
            resolved_at = processed_at
        elif document.status in ("needs_review", "blocked"):
            if will_leave_open:
                open_exceptions += 1
            else:
                dwell = timedelta(minutes=rng.uniform(2, 15))
                resolved_at = processed_at + dwell
                resolved_exceptions += 1

        _backdate(document, created_at, processed_at, resolved_at)
        db.add(document)
        db.commit()
        db.refresh(document)

        if resolved_at is not None and document.status in ("needs_review", "blocked"):
            final_status = "posted" if doc_type == "invoice" else "approved"
            actor = rng.choice(OPS_ACTORS)
            resolve_exception(db, document, new_status=final_status, actor=actor)
            # resolve_exception stamps resolved_at=now(); pin it back to our
            # synthetic dwell time so turnaround KPIs stay consistent.
            document.resolved_at = resolved_at
            db.add(document)
            db.commit()

        return document

    # ------------------------------------------------------------------
    # Invoices: exact match / partial mismatch / no settlement on file
    # ------------------------------------------------------------------
    print("Generating invoices + running OCR/reconciliation pipeline...")
    scenarios = (
        [("exact", 30)] + [("mismatch", 8)] + [("no_match", 7)]
    )
    arrival = 8.0
    for scenario, count in scenarios:
        for _ in range(count):
            invoice_seq += 1
            settlement = rng.choice(settlements)
            merchant = settlement.merchant

            if scenario == "exact":
                amount = settlement.amount
                period = settlement.period
            elif scenario == "mismatch":
                amount = round(settlement.amount * rng.uniform(1.02, 1.09), 2)
                period = settlement.period
            else:  # no_match
                amount = round(rng.uniform(3000, 150000), 2)
                # pick a period this merchant has no settlement for
                covered = {s.period for s in settlements if s.merchant_id == merchant.id}
                candidates = [p for p in ["2026-01", "2026-02", "2026-03", "2026-09"] if p not in covered]
                period = rng.choice(candidates) if candidates else "2026-09"

            fields = {
                "invoice_reference": f"INV-2026-{_pad(invoice_seq, 4)}",
                "merchant_name": merchant.name,
                "amount": amount,
                "currency": merchant.currency,
                "date": f"2026-08-{rng.randint(1, 17):02d}",
                "period": period,
            }
            text = render_invoice(fields)
            degrade = rng.random() < 0.08
            arrival += rng.uniform(3, 14)
            will_leave_open = scenario != "exact" and open_exceptions < open_exceptions_target and rng.random() < 0.35
            _process_and_schedule(
                f"invoice_{fields['invoice_reference']}.png",
                text,
                "invoice",
                fields,
                degrade,
                arrival,
                will_leave_open,
            )

    # ------------------------------------------------------------------
    # KYC: national IDs + business permits
    # ------------------------------------------------------------------
    print("Generating KYC documents + running verification pipeline...")

    def make_national_id(expired=False, degrade=False):
        first, last = rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)
        issue_year = rng.randint(2010, 2015) if expired else rng.randint(2019, 2025)
        fields = {
            "full_name": f"{first} {last}",
            "id_number": _pad(rng.randint(10000000, 39999999), 8),
            "date_of_birth": f"{rng.randint(1970, 2003)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
            "date_of_issue": f"{issue_year}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
            "date_of_expiry": f"{issue_year + 10}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
        }
        return render_national_id(fields), fields

    def make_business_permit(expired=False):
        name, *_ = rng.choice(MERCHANTS)
        fields = {
            "business_name": name,
            "permit_no": f"SBP-{_pad(rng.randint(1000, 9999), 4)}",
            "owner": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
            "trade": rng.choice(TRADES),
            "valid_from": "2025-01-01",
            "valid_until": "2025-12-31" if expired else "2026-12-31",
        }
        return render_business_permit(fields), fields

    kyc_plan = (
        [("id_clean", 14)] + [("id_degraded", 3)] + [("id_expired", 2)]
        + [("permit_clean", 13)] + [("permit_expired", 3)]
    )
    for kind, count in kyc_plan:
        for _ in range(count):
            arrival += rng.uniform(3, 12)
            if kind.startswith("id"):
                text, fields = make_national_id(expired=(kind == "id_expired"), degrade=(kind == "id_degraded"))
                doc_type = "national_id"
                degrade = kind == "id_degraded"
            else:
                text, fields = make_business_permit(expired=(kind == "permit_expired"))
                doc_type = "business_permit"
                degrade = False

            will_leave_open = kind in ("id_degraded", "id_expired", "permit_expired") and open_exceptions < open_exceptions_target and rng.random() < 0.4
            _process_and_schedule(
                f"{doc_type}_{fields.get('id_number') or fields.get('permit_no')}.png",
                text,
                doc_type,
                fields,
                degrade,
                arrival,
                will_leave_open,
            )

    # ------------------------------------------------------------------
    # Waybills
    # ------------------------------------------------------------------
    print("Generating waybills + running pipeline...")
    for i in range(20):
        arrival += rng.uniform(3, 10)
        origin = rng.choice(ORIGINS)
        destination = rng.choice([d for d in DESTINATIONS if d != origin])
        sender, *_ = rng.choice(MERCHANTS)
        receiver, *_ = rng.choice(MERCHANTS)
        fields = {
            "waybill_no": f"WB-{_pad(2200 + i, 4)}",
            "origin": origin,
            "destination": destination,
            "weight_kg": round(rng.uniform(20, 900), 1),
            "sender": sender,
            "receiver": receiver,
            "date": f"2026-08-{rng.randint(1, 17):02d}",
        }
        text = render_waybill(fields)
        degrade = rng.random() < 0.1
        _process_and_schedule(
            f"waybill_{fields['waybill_no']}.png", text, "waybill", fields, degrade, arrival, False
        )

    db.close()
    print(
        f"\nSeed complete. Open exceptions in queue: {open_exceptions}, "
        f"resolved by simulated ops review: {resolved_exceptions}."
    )


if __name__ == "__main__":
    seed()
