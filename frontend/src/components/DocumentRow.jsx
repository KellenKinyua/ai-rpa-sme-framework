import { useState } from "react";
import StatusChip from "./StatusChip";
import { DOC_TYPE_ICONS, DOC_TYPE_LABELS } from "../statusMeta";

function relativeTime(isoString) {
  const diffMs = Date.now() - new Date(isoString).getTime();
  const mins = Math.round(diffMs / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins} min ago`;
  const hours = Math.round(mins / 60);
  if (hours < 24) return `${hours}h ago`;
  return `${Math.round(hours / 24)}d ago`;
}

export default function DocumentRow({ doc }) {
  const [expanded, setExpanded] = useState(false);
  const fieldEntries = Object.entries(doc.extracted_fields || {}).filter(([, v]) => v !== null && v !== undefined);
  const preview = fieldEntries.slice(0, 2);

  return (
    <>
      <tr>
        <td className="doc-cell">
          <div className="doc-ic">{DOC_TYPE_ICONS[doc.doc_type] || "📄"}</div>
          <div>
            <div className="doc-name">{doc.filename}</div>
            <div className="doc-sub">Uploaded {relativeTime(doc.created_at)}</div>
          </div>
        </td>
        <td>{DOC_TYPE_LABELS[doc.doc_type] || doc.doc_type}</td>
        <td>
          <div className="conf">
            <div className="conf-bar">
              <div
                className={`conf-fill ${doc.ocr_confidence < 70 ? "low" : ""}`}
                style={{ width: `${Math.min(100, doc.ocr_confidence)}%` }}
              />
            </div>
            <span className="mono">{Math.round(doc.ocr_confidence)}%</span>
          </div>
        </td>
        <td>
          <div className="field-preview">
            {preview.map(([key, value]) => (
              <span className="field-pill" key={key}>
                {key.replace(/_/g, " ")}: <b>{String(value)}</b>
              </span>
            ))}
            {fieldEntries.length === 0 && <span style={{ color: "var(--text-muted)" }}>—</span>}
          </div>
        </td>
        <td>
          <StatusChip status={doc.status} />
        </td>
        <td>
          <button className="btn" onClick={() => setExpanded((e) => !e)}>
            {expanded ? "Close" : "Open"}
          </button>
        </td>
      </tr>
      {expanded && (
        <tr>
          <td colSpan={6} style={{ background: "var(--surface-sunken)" }}>
            <div style={{ display: "flex", flexWrap: "wrap", gap: "18px", fontSize: "12px", padding: "4px 0" }}>
              <div>
                <strong>Classification confidence:</strong>{" "}
                <span className="mono">{Math.round(doc.classification_confidence)}%</span>
              </div>
              <div>
                <strong>Processing time:</strong>{" "}
                <span className="mono">{doc.processing_seconds?.toFixed(2)}s</span>
              </div>
              <div style={{ width: "100%" }}>
                <strong>All extracted fields:</strong>
                <div className="field-preview" style={{ maxWidth: "none", marginTop: "6px" }}>
                  {fieldEntries.map(([key, value]) => (
                    <span className="field-pill" key={key}>
                      {key.replace(/_/g, " ")}: <b>{String(value)}</b>
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </td>
        </tr>
      )}
    </>
  );
}
