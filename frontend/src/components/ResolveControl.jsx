import { useState } from "react";

export default function ResolveControl({ approveLabel, approveStatus, onResolve }) {
  const [open, setOpen] = useState(false);
  const [note, setNote] = useState("");
  const [submitting, setSubmitting] = useState(false);

  async function submit(status) {
    setSubmitting(true);
    try {
      await onResolve(status, note);
      setOpen(false);
      setNote("");
    } finally {
      setSubmitting(false);
    }
  }

  if (!open) {
    return (
      <button className="btn" onClick={() => setOpen(true)}>
        Resolve
      </button>
    );
  }

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: "6px", minWidth: "180px" }}>
      <input
        type="text"
        placeholder="Note (optional)"
        value={note}
        onChange={(e) => setNote(e.target.value)}
        style={{
          fontSize: "11.5px",
          padding: "5px 8px",
          borderRadius: "7px",
          border: "1px solid var(--border)",
          background: "var(--surface)",
          color: "var(--text)",
        }}
      />
      <div style={{ display: "flex", gap: "6px" }}>
        <button className="btn primary" disabled={submitting} onClick={() => submit(approveStatus)}>
          {approveLabel}
        </button>
        <button className="btn" disabled={submitting} onClick={() => setOpen(false)}>
          Cancel
        </button>
      </div>
    </div>
  );
}
