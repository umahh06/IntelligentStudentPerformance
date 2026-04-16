function normalizeRisk(riskLevel = "") {
  const normalized = String(riskLevel).toLowerCase();
  if (normalized.includes("high")) return "high";
  if (normalized.includes("medium") || normalized.includes("moderate")) {
    return "medium";
  }
  return "low";
}

function RiskBadge({ riskLevel = "Low" }) {
  const label = String(riskLevel);
  const key = normalizeRisk(riskLevel);
  return (
    <span className={`risk-badge risk-${key}`}>
      {label[0]?.toUpperCase() + label.slice(1)}
    </span>
  );
}

export default RiskBadge;
