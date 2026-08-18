function TimeRow({ label, manual, automated, reductionPct }) {
  const manualPct = 100;
  const autoPct = automated == null ? 0 : Math.min(100, (automated / manual) * 100);
  return (
    <div className="compare-item">
      <span className="lbl">
        {label}
        <br />
        <span className="mono" style={{ color: "var(--text-muted)", fontSize: "11px" }}>
          turnaround, min
        </span>
      </span>
      <div className="bar-track">
        <div className="bar-row">
          <span className="tag">Manual</span>
          <div className="bar-bg">
            <div className="bar-fill before" style={{ width: `${manualPct}%` }} />
          </div>
        </div>
        <div className="bar-row">
          <span className="tag">RPA</span>
          <div className="bar-bg">
            <div className="bar-fill after" style={{ width: `${autoPct}%` }} />
          </div>
        </div>
      </div>
      <span className="result">{reductionPct != null ? `−${reductionPct}%` : "—"}</span>
    </div>
  );
}

function ErrorRateRow({ manualPct, automatedPct, reductionPct }) {
  return (
    <div className="compare-item">
      <span className="lbl">
        Data entry error rate
        <br />
        <span className="mono" style={{ color: "var(--text-muted)", fontSize: "11px" }}>
          % of documents
        </span>
      </span>
      <div className="bar-track">
        <div className="bar-row">
          <span className="tag">Manual</span>
          <div className="bar-bg">
            <div className="bar-fill before" style={{ width: `${manualPct}%` }} />
          </div>
        </div>
        <div className="bar-row">
          <span className="tag">RPA</span>
          <div className="bar-bg">
            <div className="bar-fill after" style={{ width: `${automatedPct ?? 0}%` }} />
          </div>
        </div>
      </div>
      <span className="result">{reductionPct != null ? `−${reductionPct}%` : "—"}</span>
    </div>
  );
}

export default function WorkflowComparison({ items }) {
  return (
    <div className="panel">
      <div className="panel-head">
        <h2>Manual vs. automated — by workflow</h2>
        <span className="hint">Measured against resolved documents</span>
      </div>
      <div className="panel-body compare-row">
        {items.map((item) =>
          "manual_minutes" in item ? (
            <TimeRow
              key={item.label}
              label={item.label}
              manual={item.manual_minutes}
              automated={item.automated_minutes}
              reductionPct={item.reduction_pct}
            />
          ) : (
            <ErrorRateRow
              key={item.label}
              manualPct={item.manual_pct}
              automatedPct={item.automated_pct}
              reductionPct={item.reduction_pct}
            />
          )
        )}
      </div>
    </div>
  );
}
