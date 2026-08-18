import { useState } from "react";
import Sidebar from "./components/Sidebar";
import Dashboard from "./pages/Dashboard";
import Intake from "./pages/Intake";
import Invoices from "./pages/Invoices";
import Kyc from "./pages/Kyc";
import AuditLog from "./pages/AuditLog";

const VIEWS = {
  dashboard: Dashboard,
  intake: Intake,
  invoices: Invoices,
  kyc: Kyc,
  audit: AuditLog,
};

export default function App() {
  const [activeView, setActiveView] = useState("dashboard");
  const ActiveView = VIEWS[activeView] || Dashboard;

  return (
    <div className="shell">
      <Sidebar activeView={activeView} onNavigate={setActiveView} />
      <main>
        <ActiveView />
      </main>
    </div>
  );
}
