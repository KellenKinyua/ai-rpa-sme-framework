export default function KpiCard({ label, value, unit, delta_label, delta_direction }) {
  return (
    <div className="kpi-card">
      <span className="kpi-label">{label}</span>
      <span className="kpi-value mono">
        {value}
        <span className="unit">{unit}</span>
      </span>
      <span className={`kpi-delta ${delta_direction}`}>{delta_label}</span>
    </div>
  );
}
