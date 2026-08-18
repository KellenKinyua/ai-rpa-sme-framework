import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    String,
    Float,
    DateTime,
    ForeignKey,
    JSON,
    Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


def _uuid() -> str:
    return uuid.uuid4().hex[:12]


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class DocType(str, enum.Enum):
    invoice = "invoice"
    national_id = "national_id"
    business_permit = "business_permit"
    waybill = "waybill"
    unknown = "unknown"


class DocStatus(str, enum.Enum):
    processing = "processing"
    auto_approved = "auto_approved"
    needs_review = "needs_review"
    blocked = "blocked"
    resolved = "resolved"  # was needs_review/blocked, a human has since closed it out


class Merchant(Base):
    __tablename__ = "merchants"

    id = Column(String, primary_key=True, default=_uuid)
    name = Column(String, nullable=False)
    business_type = Column(String, nullable=False)
    country = Column(String, nullable=False)
    currency = Column(String, nullable=False)
    risk_level = Column(String, default="low")
    onboarded_at = Column(DateTime, default=utcnow)

    documents = relationship("Document", back_populates="merchant")
    settlements = relationship("SettlementRecord", back_populates="merchant")


class SettlementRecord(Base):
    """Ledger records produced by the payment rails, which merchant invoices
    get reconciled against."""

    __tablename__ = "settlement_records"

    id = Column(String, primary_key=True, default=_uuid)
    reference = Column(String, nullable=False, unique=True)
    merchant_id = Column(String, ForeignKey("merchants.id"), nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, nullable=False)
    period = Column(String, nullable=False)  # e.g. "2026-07"
    created_at = Column(DateTime, default=utcnow)

    merchant = relationship("Merchant", back_populates="settlements")


class Document(Base):
    __tablename__ = "documents"

    id = Column(String, primary_key=True, default=_uuid)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    doc_type = Column(String, default=DocType.unknown.value)
    classification_confidence = Column(Float, default=0.0)
    ocr_text = Column(Text, default="")
    ocr_confidence = Column(Float, default=0.0)
    extracted_fields = Column(JSON, default=dict)
    status = Column(String, default=DocStatus.processing.value)
    merchant_id = Column(String, ForeignKey("merchants.id"), nullable=True)

    # Field-level extraction accuracy vs. known ground truth (0-100), only
    # populated for seeded/synthetic documents where ground truth exists.
    extraction_accuracy = Column(Float, nullable=True)

    created_at = Column(DateTime, default=utcnow)
    processed_at = Column(DateTime, nullable=True)
    processing_seconds = Column(Float, nullable=True)
    # When the document reached a terminal state -- either the instant the
    # bot auto-approved it, or when a human resolved an exception. Turnaround
    # KPIs are measured against this, not processed_at, so a straight-through
    # bot decision and a human-assisted one are compared on the same basis.
    resolved_at = Column(DateTime, nullable=True)

    merchant = relationship("Merchant", back_populates="documents")
    reconciliation = relationship(
        "ReconciliationRecord", back_populates="document", uselist=False
    )
    kyc_record = relationship("KYCRecord", back_populates="document", uselist=False)


class ReconciliationRecord(Base):
    __tablename__ = "reconciliation_records"

    id = Column(String, primary_key=True, default=_uuid)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    settlement_record_id = Column(String, ForeignKey("settlement_records.id"), nullable=True)

    invoice_reference = Column(String, nullable=True)
    merchant_name = Column(String, nullable=True)
    extracted_amount = Column(Float, nullable=True)
    matched_amount = Column(Float, nullable=True)
    currency = Column(String, nullable=True)

    match_type = Column(String, nullable=False)  # exact | partial | none
    variance_pct = Column(Float, nullable=True)
    status = Column(String, nullable=False)  # posted | review | blocked
    notes = Column(String, nullable=True)

    created_at = Column(DateTime, default=utcnow)

    document = relationship("Document", back_populates="reconciliation")


class KYCRecord(Base):
    __tablename__ = "kyc_records"

    id = Column(String, primary_key=True, default=_uuid)
    document_id = Column(String, ForeignKey("documents.id"), nullable=False)
    merchant_id = Column(String, ForeignKey("merchants.id"), nullable=True)

    applicant_name = Column(String, nullable=True)
    doc_subtype = Column(String, nullable=False)
    checks_passed = Column(JSON, default=list)
    checks_failed = Column(JSON, default=list)
    risk_level = Column(String, nullable=False)  # low | medium | high
    status = Column(String, nullable=False)  # approved | review | rejected
    notes = Column(String, nullable=True)

    created_at = Column(DateTime, default=utcnow)

    document = relationship("Document", back_populates="kyc_record")


class AuditLogEntry(Base):
    __tablename__ = "audit_log"

    id = Column(String, primary_key=True, default=_uuid)
    timestamp = Column(DateTime, default=utcnow)
    actor = Column(String, nullable=False)  # "system" | "ocr_engine" | "ops.<name>"
    event = Column(String, nullable=False)
    reference = Column(String, nullable=True)
    document_id = Column(String, ForeignKey("documents.id"), nullable=True)
