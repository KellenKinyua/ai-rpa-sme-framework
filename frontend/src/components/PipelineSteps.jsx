export default function PipelineSteps({ steps }) {
  return (
    <div className="panel">
      <div className="panel-head">
        <h2>Processing pipeline</h2>
        <span className="hint">Shared intake, per-workflow rules</span>
      </div>
      <div className="panel-body">
        <div className="pipeline">
          {steps.map((step) => (
            <div className="step" key={step.n}>
              <span className="n">{step.n}</span>
              <span className="t">{step.title}</span>
              <span className="d">{step.detail}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
