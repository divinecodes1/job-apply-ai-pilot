import type { LucideIcon } from "lucide-react";

export function MetricCard({
  icon: Icon,
  label,
  value,
}: {
  icon: LucideIcon;
  label: string;
  value: string | number;
}) {
  return (
    <div className="card metric">
      <div className="metric-icon">
        <Icon size={18} />
      </div>
      <div className="metric-value">{value}</div>
      <div className="muted small">{label}</div>
    </div>
  );
}
