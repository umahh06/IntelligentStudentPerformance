import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ChartsSection from "../components/ChartsSection";
import LoadingSpinner from "../components/LoadingSpinner";
import StatCard from "../components/StatCard";
import { useAuth } from "../context/AuthContext";
import { getDashboardSummary, getDashboardTrends } from "../api/predictionApi";

function DashboardPage() {
  const { user } = useAuth();
  const [summary, setSummary] = useState({
    total_predictions: 0,
    average_score: 0,
    risk_distribution: { low: 0, medium: 0, high: 0 },
  });
  const [trendData, setTrendData] = useState([]);
  const [comparisonData, setComparisonData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let isMounted = true;
    const fetchDashboardData = async () => {
      setLoading(true);
      setError("");
      try {
        const [summaryResp, trendResp] = await Promise.all([
          getDashboardSummary(),
          getDashboardTrends(),
        ]);

        if (!isMounted) return;

        setSummary({
          total_predictions:
            summaryResp.total_predictions ?? summaryResp.totalPredictions ?? 0,
          average_score: Number(
            summaryResp.average_score ?? summaryResp.averageScore ?? 0
          ),
          risk_distribution:
            summaryResp.risk_distribution || {
              low: summaryResp.low_risk ?? 0,
              medium: summaryResp.medium_risk ?? 0,
              high: summaryResp.high_risk ?? 0,
            },
        });

        const rawTrends = Array.isArray(trendResp.performance_trends)
          ? trendResp.performance_trends
          : Array.isArray(trendResp.trends)
            ? trendResp.trends
            : [];

        const rawComparison = Array.isArray(trendResp.comparison)
          ? trendResp.comparison
          : Array.isArray(trendResp.comparison_data)
            ? trendResp.comparison_data
            : [];

        setTrendData(
          rawTrends.map((item) => ({
            label: item.label || item.date || item.week,
            score: Number(item.score ?? item.predicted_score ?? 0),
          }))
        );

        setComparisonData(
          rawComparison.map((item) => ({
            name: item.name || item.metric || "Metric",
            predicted: Number(item.predicted ?? item.predicted_score ?? 0),
            average: Number(item.average ?? item.avg ?? 0),
          }))
        );
      } catch (err) {
        if (!isMounted) return;
        const apiMessage =
          err?.response?.data?.detail || err?.response?.data?.message;
        setError(apiMessage || "Unable to load dashboard data.");
      } finally {
        if (isMounted) setLoading(false);
      }
    };

    fetchDashboardData();
    return () => {
      isMounted = false;
    };
  }, []);

  return (
    <section className="page-space">
      <div className="page-head">
        <div>
          <h1>Dashboard</h1>
          <p className="muted-text">
            Welcome {user?.name || "Student"}, here is your latest prediction
            overview.
          </p>
        </div>
        <Link to="/predict" className="primary-btn inline-action">
          New Prediction
        </Link>
      </div>

      {loading && <LoadingSpinner label="Loading dashboard..." />}
      {error && <p className="error-text">{error}</p>}

      {!loading && !error && (
        <>
          <section className="stats-grid">
            <StatCard
              title="Total Predictions"
              value={summary.total_predictions}
              accent="blue"
            />
            <StatCard
              title="Average Score"
              value={summary.average_score.toFixed(2)}
              accent="green"
            />
            <StatCard
              title="Risk Distribution"
              value={`L:${summary.risk_distribution.low} M:${summary.risk_distribution.medium} H:${summary.risk_distribution.high}`}
              accent="orange"
            />
          </section>

          <ChartsSection
            trends={trendData}
            comparison={comparisonData}
            riskDistribution={summary.risk_distribution}
          />
        </>
      )}
    </section>
  );
}

export default DashboardPage;
