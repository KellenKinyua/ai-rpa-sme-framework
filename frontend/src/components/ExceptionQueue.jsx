import StatusChip from "./StatusChip";

export default function ExceptionQueue({ items }) {
  return (
    <div className="panel">
      <div className="panel-head">
        <h2>Exception queue</h2>
        <span className="hint">{items.length} open</span>
      </div>
      <div className="panel-body" style={{ display: "flex", flexDirection: "column", gap: "10px" }}>
        {items.length === 0 && <div className="empty-state">No open exceptions — queue is clear.</div>}
        {items.map((item, i) => (
          <div
            key={item.document_id}
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              paddingBottom: i < items.length - 1 ? "10px" : 0,
              borderBottom: i < items.length - 1 ? "1px solid var(--border)" : "none",
              gap: "10px",
            }}
          >
            <div>
              <div style={{ fontWeight: 600 }}>{item.reference}</div>
              <div style={{ fontSize: "11px", color: "var(--text-muted)" }}>{item.summary}</div>
            </div>
            <StatusChip status={item.status} />
          </div>
        ))}
      </div>
    </div>
  );
}
