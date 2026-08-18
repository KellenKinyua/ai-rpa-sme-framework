import { statusMeta } from "../statusMeta";

export default function StatusChip({ status }) {
  const { className, label } = statusMeta(status);
  return <span className={`chip ${className}`}>{label}</span>;
}
