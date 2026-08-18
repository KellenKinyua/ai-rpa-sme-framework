import { api } from "../api/client";
import { useAsync } from "../hooks/useAsync";
import StatusChip from "../components/StatusChip";
import ResolveControl from "../components/ResolveControl";

const RISK_CLASS = { low: "ok", medium: "review", high: "err" };

export default function Kyc() {
  const { data: records, error, loading, reload } = useAsync(() => api.listKyc(), []);

  return (
    <section>
      <div className="topbar">
        <div>
          <h1>KYC / onboarding verification</h1>
          <p className="desc">ID and business-document checks against completeness &amp; expiry rules</p>
        </div>
        <button className="btn" onClick={reload}>
          ↻ Refresh
        </button>
      </div>

      <div className="panel">
        <div className="table-scroll">
          {error && <div className="error-banner" style={{ margin: "18px" }}>Could not load records: {error}</div>}
          {loading && !records && <div className="empty-state">Loading…</div>}
          {records && records.length === 0 && (
            <div className="empty-state">No KYC documents processed yet — upload one from Document Intake.</div>
          )}
          {records && records.length > 0 && (
            <table>
              <thead>
                <tr>
                  <th>Applicant</th>
                  <th>Document</th>
                  <th>Checks</th>
                  <th>Risk</th>
                  <th>Status</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {records.map((r) => (
                  <tr key={r.id}>
                    <td>{r.applicant_name || "—"}</td>
                    <td>{r.doc_subtype === "national_id" ? "National ID" : "Business permit"}</td>
                    <td style={{ color: "var(--text-muted)" }}>{r.notes}</td>
                    <td>
                      <span className={`chip ${RISK_CLASS[r.risk_level] || "proc"}`}>{r.risk_level}</span>
                    </td>
                    <td>
                      <StatusChip status={r.status} />
                    </td>
                    <td>
                      {(r.status === "review" || r.status === "rejected") && (
                        <ResolveControl
                          approveLabel="Approve"
                          approveStatus="approved"
                          onResolve={(status, note) =>
                            api
                              .resolveKyc(r.document_id, { status, actor: "ops.reviewer", note: note || undefined })
                              .then(reload)
                          }
                        />
                      )}
                    </td>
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
