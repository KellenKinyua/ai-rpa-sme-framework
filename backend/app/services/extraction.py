"""Rule-based field extraction.

After OCR + classification tell us *what* a document is, this module pulls
the structured fields *out* of the raw OCR text using per-doc-type regexes.
This is the same "structured extraction after classification" approach used
by real RPA/IDP tools, kept transparent and debuggable for a defense panel
(no black-box LLM call involved).
"""
from __future__ import annotations

import re
from typing import Any

_MONEY_RE = r"([A-Z]{3})?\s*([\d,]+\.\d{2}|[\d,]{3,})"


def _search(pattern: str, text: str, flags=re.IGNORECASE) -> str | None:
    m = re.search(pattern, text, flags)
    return m.group(1).strip() if m else None


def _clean_amount(raw: str | None) -> float | None:
    if not raw:
        return None
    try:
        return float(raw.replace(",", ""))
    except ValueError:
        return None


def extract_invoice(text: str) -> dict[str, Any]:
    fields: dict[str, Any] = {}
    fields["invoice_reference"] = _search(r"Invoice\s*No:\s*([A-Z0-9\-]+)", text)
    fields["merchant_name"] = _search(r"Merchant:\s*([A-Za-z0-9&.,'\- ]+?)(?:\n|$)", text)
    fields["date"] = _search(r"^Date:\s*(\d{4}-\d{2}-\d{2})", text, re.IGNORECASE | re.MULTILINE)
    fields["currency"] = _search(r"Currency:\s*([A-Z]{3})", text)

    amount_match = re.search(
        r"Amount Due[:\s]+(?:([A-Z]{3})\s*)?([\d,]+\.\d{2})", text, re.IGNORECASE
    )
    if amount_match:
        if not fields.get("currency"):
            fields["currency"] = amount_match.group(1)
        fields["amount"] = _clean_amount(amount_match.group(2))
    else:
        fields["amount"] = None

    fields["period"] = _search(r"period\s+(\d{4}-\d{2})", text)
    return fields


def extract_national_id(text: str) -> dict[str, Any]:
    return {
        "full_name": _search(r"Full Names?[:\s]+([A-Za-z .'\-]+?)(?:\n|$)", text),
        "id_number": _search(r"ID Number[:\s]+(\d{6,9})", text),
        "date_of_birth": _search(r"Date of Birth[:\s]+(\d{4}-\d{2}-\d{2})", text),
        "date_of_issue": _search(r"Date of Issue[:\s]+(\d{4}-\d{2}-\d{2})", text),
        "date_of_expiry": _search(r"Date of Expiry[:\s]+(\d{4}-\d{2}-\d{2})", text),
    }


def extract_business_permit(text: str) -> dict[str, Any]:
    return {
        "business_name": _search(r"Business Name[:\s]+([A-Za-z0-9&.,'\- ]+?)(?:\n|$)", text),
        "permit_no": _search(r"Permit No[:\s]+([A-Z0-9\-]+)", text),
        "owner": _search(r"Owner[:\s]+([A-Za-z .'\-]+?)(?:\n|$)", text),
        "trade": _search(r"Nature of Trade[:\s]+([A-Za-z &]+?)(?:\n|$)", text),
        "valid_from": _search(r"Valid From[:\s]+(\d{4}-\d{2}-\d{2})", text),
        "valid_until": _search(r"Valid Until[:\s]+(\d{4}-\d{2}-\d{2})", text),
    }


def extract_waybill(text: str) -> dict[str, Any]:
    weight = _search(r"Weight[:\s]+([\d.]+)\s*kg", text)
    return {
        "waybill_no": _search(r"Waybill No[:\s]+([A-Z0-9\-]+)", text),
        "origin": _search(r"Route[:\s]+([A-Za-z ]+?)\s+to\s+", text),
        "destination": _search(r"\bto\s+([A-Za-z ]+?)(?:\n|$)", text),
        "weight_kg": float(weight) if weight else None,
        "sender": _search(r"Sender[:\s]+([A-Za-z0-9&.,'\- ]+?)(?:\n|$)", text),
        "receiver": _search(r"Receiver[:\s]+([A-Za-z0-9&.,'\- ]+?)(?:\n|$)", text),
        "date": _search(r"\bDate[:\s]+(\d{4}-\d{2}-\d{2})", text),
    }


_EXTRACTORS = {
    "invoice": extract_invoice,
    "national_id": extract_national_id,
    "business_permit": extract_business_permit,
    "waybill": extract_waybill,
}


def extract_fields(doc_type: str, text: str) -> dict[str, Any]:
    extractor = _EXTRACTORS.get(doc_type)
    if not extractor:
        return {}
    return extractor(text)
