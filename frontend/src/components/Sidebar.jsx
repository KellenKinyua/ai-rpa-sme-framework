const NAV = [
  { section: "Overview", items: [{ id: "dashboard", icon: "▤", label: "Dashboard" }] },
  {
    section: "Workflows",
    items: [
      { id: "intake", icon: "⇪", label: "Document Intake" },
      { id: "invoices", icon: "⟷", label: "Invoice Reconciliation" },
      { id: "kyc", icon: "✓", label: "KYC / Onboarding" },
    ],
  },
  { section: "Oversight", items: [{ id: "audit", icon: "≡", label: "Audit Log" }] },
];

export default function Sidebar({ activeView, onNavigate }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">Z</div>
        <div className="brand-text">
          <span className="name">Zola Pay Console</span>
          <span className="sub">AI-Driven RPA</span>
        </div>
      </div>

      <nav>
        {NAV.map((group) => (
          <div key={group.section}>
            <div className="nav-label">{group.section}</div>
            {group.items.map((item) => (
              <button
                key={item.id}
                className={`nav-item ${activeView === item.id ? "active" : ""}`}
                onClick={() => onNavigate(item.id)}
              >
                <span className="ic">{item.icon}</span> {item.label}
              </button>
            ))}
          </div>
        ))}
      </nav>

      <div className="sidebar-foot">
        <span className="env-pill">Live Pipeline</span>
        <div style={{ marginTop: "10px" }}>Synthetic merchant data, real OCR/AI processing</div>
      </div>
    </aside>
  );
}
