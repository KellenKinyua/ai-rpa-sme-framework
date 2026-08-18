import { api } from "../api/client";
import { useAsync } from "../hooks/useAsync";

function formatTimestamp(iso) {
  const d = new Date(iso);
  return d.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}

export default function AuditLog() {
  const { data: entries, error, loading, reload } = useAsync(() => api.listAuditLog(), []);

  return (
    <section>
      <div className="topbar">
        <div>
          <h1>Audit log</h1>
          <p className="desc">Immutable trail of every automated decision, for compliance &amp; the defense panel</p>
        </div>
        <button className="btn" onClick={reload}>
          ↻ Refresh
        </button>
      </div>

      <div className="panel">
        <div className="table-scroll">
          {error && <div className="error-banner" style={{ margin: "18px" }}>Could not load audit log: {error}</div>}
          {loading && !entries && <div className="empty-state">Loading…</div>}
          {entries && entries.length === 0 && <div className="empty-state">No activity yet.</div>}
          {entries && entries.length > 0 && (
            <table>
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>Actor</th>
                  <th>Event</th>
                  <th>Reference</th>
                </tr>
              </thead>
              <tbody>
                {entries.map((e) => (
                  <tr key={e.id}>
                    <td className="mono">{formatTimestamp(e.timestamp)}</td>
                    <td>{e.actor}</td>
                    <td>{e.event}</td>
                    <td className="mono">{e.reference || "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </section>
  );
}
