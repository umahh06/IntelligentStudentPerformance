function StatCard({ title, value, accent = "blue" }) {
  return (
    <article className={`stat-card accent-${accent}`}>
      <p className="stat-title">{title}</p>
      <h3 className="stat-value">{value}</h3>
    </article>
  );
}

export default StatCard;
