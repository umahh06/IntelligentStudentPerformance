import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Cell,
} from "recharts";

const pieColors = ["#2dd4bf", "#f59e0b", "#ef4444"];

function ChartsSection({ trends = [], comparison = [], riskDistribution = {} }) {
  const trendData =
    trends.length > 0
      ? trends
      : [
          { label: "Week 1", score: 72 },
          { label: "Week 2", score: 76 },
          { label: "Week 3", score: 79 },
          { label: "Week 4", score: 84 },
        ];

  const comparisonData =
    comparison.length > 0
      ? comparison
      : [
          { name: "Attendance", predicted: 82, average: 74 },
          { name: "Assignments", predicted: 88, average: 78 },
          { name: "Behavior", predicted: 80, average: 72 },
        ];

  const pieData = [
    { name: "Low", value: Number(riskDistribution.low || 0) },
    { name: "Medium", value: Number(riskDistribution.medium || 0) },
    { name: "High", value: Number(riskDistribution.high || 0) },
  ];

  return (
    <section className="charts-grid">
      <article className="card">
        <div className="card-head">
          <h3>Performance Trends</h3>
          <p>Predicted score progression over time</p>
        </div>
        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height={290}>
            <LineChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="label" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip />
              <Legend />
              <Line
                type="monotone"
                dataKey="score"
                name="Score"
                stroke="#0ea5e9"
                strokeWidth={3}
                dot={{ fill: "#0ea5e9" }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </article>

      <article className="card">
        <div className="card-head">
          <h3>Comparison Chart</h3>
          <p>Prediction vs cohort average</p>
        </div>
        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height={290}>
            <BarChart data={comparisonData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="name" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip />
              <Legend />
              <Bar dataKey="predicted" fill="#10b981" name="Predicted" />
              <Bar dataKey="average" fill="#f97316" name="Average" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </article>

      <article className="card">
        <div className="card-head">
          <h3>Risk Distribution</h3>
          <p>Current spread across risk classes</p>
        </div>
        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height={290}>
            <PieChart>
              <Pie
                data={pieData}
                cx="50%"
                cy="50%"
                outerRadius={95}
                dataKey="value"
                label
              >
                {pieData.map((entry, idx) => (
                  <Cell key={entry.name} fill={pieColors[idx % pieColors.length]} />
                ))}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </article>
    </section>
  );
}

export default ChartsSection;
