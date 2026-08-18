import { api } from "../api/client";
import { useAsync } from "../hooks/useAsync";
import KpiCard from "../components/KpiCard";
import WorkflowComparison from "../components/WorkflowComparison";
import ExceptionQueue from "../components/ExceptionQueue";
import PipelineSteps from "../components/PipelineSteps";

export default function Dashboard() {
  const { data, error, loading, reload } = useAsync(() => api.getDashboard(), []);

  return (
    <section>
      <div className="topbar">
        <div>
          <h1>Back-office automation overview</h1>
          <p className="desc">
            Manual vs. AI-driven RPA performance, computed live from every document the pipeline has
            processed
          </p>
        </div>
        <button className="btn" onClick={reload}>
          ↻ Refresh
        </button>
      </div>

      {error && <div className="error-banner">Could not load dashboard: {error}</div>}
      {loading && !data && <div className="empty-state">Loading dashboard…</div>}

      {data && (
        <>
          <div className="kpi-grid">
            {data.kpis.map((kpi) => (
              <KpiCard key={kpi.label} {...kpi} />
            ))}
          </div>

          <div className="two-col">
            <WorkflowComparison items={data.workflow_comparison} />
            <ExceptionQueue items={data.exception_queue} />
          </div>

          <PipelineSteps steps={data.pipeline_steps} />
        </>
      )}
    </section>
  );
}
