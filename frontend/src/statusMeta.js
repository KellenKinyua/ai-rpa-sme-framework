const STATUS_META = {
  auto_approved: { className: "ok", label: "Auto-approved" },
  resolved: { className: "ok", label: "Resolved" },
  posted: { className: "ok", label: "Posted" },
  approved: { className: "ok", label: "Approved" },
  needs_review: { className: "review", label: "Needs review" },
  review: { className: "review", label: "Review" },
  blocked: { className: "err", label: "Blocked" },
  rejected: { className: "err", label: "Rejected" },
  processing: { className: "proc", label: "Processing" },
};

export function statusMeta(status) {
  return STATUS_META[status] || { className: "proc", label: status };
}

export const DOC_TYPE_LABELS = {
  invoice: "Invoice",
  national_id: "National ID",
  business_permit: "Business permit",
  waybill: "Waybill",
  unknown: "Unknown",
};

export const DOC_TYPE_ICONS = {
  invoice: "📄",
  national_id: "🪪",
  business_permit: "🏷️",
  waybill: "📦",
  unknown: "❔",
};
