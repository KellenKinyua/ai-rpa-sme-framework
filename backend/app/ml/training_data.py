"""Synthetic document text generation, shared by:

1. the classifier trainer (app/ml/train_classifier.py), which needs many
   labelled text samples, and
2. the seed data generator (seed/generate_documents.py), which renders these
   same templates onto images so the OCR pipeline has something real to read.

Domain: a pan-African merchant payments platform ("Zola Pay", fictional --
modelled on the business shape of firms like Cellulant/Flutterwave: merchant
collections & payouts across multiple African markets) processing invoices,
KYC documents, and logistics waybills for its merchants.

Each doc type exposes a `render_<type>(fields)` function that turns a fields
dict into the OCR-able text, plus a `_<type>(rng, seq)` convenience wrapper
that fills in random fields for classifier-training purposes. The seed
script uses `render_*` directly so it can force specific scenarios (an exact
settlement match, an amount mismatch, an expired ID, ...).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

MERCHANTS = [
    ("Zuri Traders", "Retail", "Kenya", "KES"),
    ("Highland Fuels", "Fuel & Energy", "Kenya", "KES"),
    ("Coastal Cargo Ltd", "Logistics", "Kenya", "KES"),
    ("Nairobi Print Co.", "Printing & Media", "Kenya", "KES"),
    ("Lagos Fresh Foods", "FMCG", "Nigeria", "NGN"),
    ("Accra Textiles Hub", "Apparel", "Ghana", "GHS"),
    ("Kampala Agro Traders", "Agriculture", "Uganda", "UGX"),
    ("Dar Logistics Partners", "Logistics", "Tanzania", "TZS"),
    ("Kisumu Boda Connect", "Transport", "Kenya", "KES"),
    ("Mombasa Marine Supplies", "Marine & Trade", "Kenya", "KES"),
    ("Eldoret Grain Millers", "Agriculture", "Kenya", "KES"),
    ("Kigali Craft Collective", "Retail", "Rwanda", "RWF"),
]

FIRST_NAMES = ["James", "Amina", "David", "Grace", "Peter", "Faith", "Brian", "Njeri", "Kwame", "Adaeze"]
LAST_NAMES = ["Mwangi", "Wanjiru", "Kiptoo", "Achieng", "Otieno", "Kamau", "Njoroge", "Wafula", "Odhiambo", "Cherop"]

TRADES = ["General Trade", "Retail Merchandise", "Wholesale Distribution", "Food & Beverage", "Transport Services"]
ORIGINS = ["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Eldoret"]
DESTINATIONS = ["Mombasa", "Kampala", "Dar es Salaam", "Kigali", "Nairobi"]

_rand = random.Random(20260818)


def _pad(n: int, width: int) -> str:
    return str(n).zfill(width)


@dataclass
class SyntheticDoc:
    doc_type: str
    text: str
    fields: dict = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Invoice
# ---------------------------------------------------------------------------

def render_invoice(fields: dict) -> str:
    return (
        "ZOLA PAY MERCHANT SETTLEMENT INVOICE\n"
        f"Invoice No: {fields['invoice_reference']}\n"
        f"Merchant: {fields['merchant_name']}\n"
        f"Date: {fields['date']}\n"
        f"Amount Due: {fields['currency']} {fields['amount']:,.2f}\n"
        f"Currency: {fields['currency']}\n"
        f"Description: Weekly collections payout for period {fields['period']}\n"
        "Status: Pending Approval\n"
    )


def _invoice(rng: random.Random, seq: int) -> SyntheticDoc:
    name, biz_type, country, currency = rng.choice(MERCHANTS)
    fields = {
        "invoice_reference": f"INV-2026-{_pad(400 + seq, 4)}",
        "merchant_name": name,
        "amount": round(rng.uniform(3000, 180000), 2),
        "currency": currency,
        "date": f"2026-{rng.randint(1, 8):02d}-{rng.randint(1, 28):02d}",
        "period": f"2026-{rng.randint(1, 8):02d}",
    }
    return SyntheticDoc("invoice", render_invoice(fields), fields)


# ---------------------------------------------------------------------------
# National ID
# ---------------------------------------------------------------------------

def render_national_id(fields: dict) -> str:
    return (
        "REPUBLIC OF KENYA\n"
        "NATIONAL IDENTITY CARD\n"
        f"Full Names: {fields['full_name']}\n"
        f"ID Number: {fields['id_number']}\n"
        f"Date of Birth: {fields['date_of_birth']}\n"
        f"Date of Issue: {fields['date_of_issue']}\n"
        f"Date of Expiry: {fields['date_of_expiry']}\n"
    )


def _national_id(rng: random.Random, seq: int) -> SyntheticDoc:
    first = rng.choice(FIRST_NAMES)
    last = rng.choice(LAST_NAMES)
    dob_year = rng.randint(1970, 2003)
    issue_year = rng.randint(2018, 2025)
    fields = {
        "full_name": f"{first} {last}",
        "id_number": _pad(rng.randint(10000000, 39999999), 8),
        "date_of_birth": f"{dob_year}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
        "date_of_issue": f"{issue_year}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
        "date_of_expiry": f"{issue_year + 10}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
    }
    return SyntheticDoc("national_id", render_national_id(fields), fields)


# ---------------------------------------------------------------------------
# Business permit
# ---------------------------------------------------------------------------

def render_business_permit(fields: dict) -> str:
    return (
        "COUNTY GOVERNMENT SINGLE BUSINESS PERMIT\n"
        f"Business Name: {fields['business_name']}\n"
        f"Permit No: {fields['permit_no']}\n"
        f"Owner: {fields['owner']}\n"
        f"Nature of Trade: {fields['trade']}\n"
        f"Valid From: {fields['valid_from']}\n"
        f"Valid Until: {fields['valid_until']}\n"
    )


def _business_permit(rng: random.Random, seq: int) -> SyntheticDoc:
    name, biz_type, country, currency = rng.choice(MERCHANTS)
    fields = {
        "business_name": name,
        "permit_no": f"SBP-{_pad(rng.randint(1000, 9999), 4)}",
        "owner": f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}",
        "trade": rng.choice(TRADES),
        "valid_from": f"2025-{rng.randint(1, 12):02d}-01",
        "valid_until": f"2026-{rng.randint(1, 12):02d}-28",
    }
    return SyntheticDoc("business_permit", render_business_permit(fields), fields)


# ---------------------------------------------------------------------------
# Waybill
# ---------------------------------------------------------------------------

def render_waybill(fields: dict) -> str:
    return (
        "ZOLA LOGISTICS PARTNER NETWORK\n"
        "WAYBILL / DELIVERY NOTE\n"
        f"Waybill No: {fields['waybill_no']}\n"
        f"Route: {fields['origin']} to {fields['destination']}\n"
        f"Weight: {fields['weight_kg']} kg\n"
        f"Sender: {fields['sender']}\n"
        f"Receiver: {fields['receiver']}\n"
        f"Date: {fields['date']}\n"
    )


def _waybill(rng: random.Random, seq: int) -> SyntheticDoc:
    origin = rng.choice(ORIGINS)
    destination = rng.choice([d for d in DESTINATIONS if d != origin])
    sender, *_ = rng.choice(MERCHANTS)
    receiver, *_ = rng.choice(MERCHANTS)
    fields = {
        "waybill_no": f"WB-{_pad(2200 + seq, 4)}",
        "origin": origin,
        "destination": destination,
        "weight_kg": round(rng.uniform(20, 900), 1),
        "sender": sender,
        "receiver": receiver,
        "date": f"2026-{rng.randint(1, 8):02d}-{rng.randint(1, 28):02d}",
    }
    return SyntheticDoc("waybill", render_waybill(fields), fields)


GENERATORS = {
    "invoice": _invoice,
    "national_id": _national_id,
    "business_permit": _business_permit,
    "waybill": _waybill,
}


def generate(doc_type: str, seq: int, seed: int | None = None) -> SyntheticDoc:
    rng = random.Random(seed) if seed is not None else _rand
    return GENERATORS[doc_type](rng, seq)


def generate_corpus(per_class: int = 60, seed: int = 42) -> list[SyntheticDoc]:
    rng = random.Random(seed)
    docs: list[SyntheticDoc] = []
    for doc_type in GENERATORS:
        for i in range(per_class):
            docs.append(GENERATORS[doc_type](rng, i))
    return docs
