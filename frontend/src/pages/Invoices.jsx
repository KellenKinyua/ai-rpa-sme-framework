import { api } from "../api/client";
import { useAsync } from "../hooks/useAsync";
import StatusChip from "../components/StatusChip";
import ResolveControl from "../components/ResolveControl";

function formatAmount(amount, currency) {
  if (amount == null) return "—";
  return `${currency || ""} ${amount.toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;
}

export default function Invoices() {
  const { data: records, error, loading, reload } = useAsync(() => api.listReconciliation(), []);

  return (
    <section>
      <div className="topbar">
        <div>
          <h1>Invoice &amp; payment reconciliation</h1>
          <p className="desc">Extracted invoice fields matched against the settlement ledger</p>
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
            <div className="empty-state">No invoices processed yet — upload one from Document Intake.</div>
          )}
          {records && records.length > 0 && (
            <table>
              <thead>
                <tr>
                  <th>Invoice</th>
                  <th>Merchant</th>
                  <th>Amount</th>
                  <th>Ledger match</th>
                  <th>Status</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {records.map((r) => (
                  <tr key={r.id}>
                    <td className="mono doc-name">{r.invoice_reference || "—"}</td>
                    <td>{r.merchant_name || "—"}</td>
                    <td className="mono">{formatAmount(r.extracted_amount, r.currency)}</td>
                    <td style={{ color: "var(--text-muted)" }}>{r.notes}</td>
                    <td>
                      <StatusChip status={r.status} />
                    </td>
                    <td>
                      {(r.status === "review" || r.status === "blocked") && (
                        <ResolveControl
                          approveLabel="Post"
                          approveStatus="posted"
                          onResolve={(status, note) =>
                            api
                              .resolveReconciliation(r.document_id, { status, actor: "ops.reviewer", note: note || undefined })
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
