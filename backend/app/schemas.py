from datetime import datetime
from typing import Optional, Any

from pydantic import BaseModel, ConfigDict


class MerchantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    business_type: str
    country: str
    currency: str
    risk_level: str


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    filename: str
    doc_type: str
    classification_confidence: float
    ocr_confidence: float
    extracted_fields: dict[str, Any]
    status: str
    merchant_id: Optional[str] = None
    created_at: datetime
    processed_at: Optional[datetime] = None
    processing_seconds: Optional[float] = None


class ReconciliationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    document_id: str
    invoice_reference: Optional[str]
    merchant_name: Optional[str]
    extracted_amount: Optional[float]
    matched_amount: Optional[float]
    currency: Optional[str]
    match_type: str
    variance_pct: Optional[float]
    status: str
    notes: Optional[str]
    created_at: datetime


class KYCOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    document_id: str
    merchant_id: Optional[str]
    applicant_name: Optional[str]
    doc_subtype: str
    checks_passed: list[str]
    checks_failed: list[str]
    risk_level: str
    status: str
    notes: Optional[str]
    created_at: datetime


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    timestamp: datetime
    actor: str
    event: str
    reference: Optional[str]
    document_id: Optional[str]


class ResolveRequest(BaseModel):
    status: str  # posted | approved | rejected | blocked
    actor: str = "ops.reviewer"
    note: Optional[str] = None


class KPIValue(BaseModel):
    label: str
    value: float
    unit: str
    delta_label: str
    delta_direction: str  # good | warn


class DashboardOut(BaseModel):
    kpis: list[KPIValue]
    workflow_comparison: list[dict[str, Any]]
    exception_queue: list[dict[str, Any]]
    pipeline_steps: list[dict[str, str]]
