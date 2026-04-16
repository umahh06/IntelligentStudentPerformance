import { useEffect, useState } from "react";
import { getPredictionHistory } from "../api/predictionApi";
import LoadingSpinner from "../components/LoadingSpinner";
import RiskBadge from "../components/RiskBadge";

function HistoryPage() {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;

    const loadHistory = async () => {
      setLoading(true);
      setError("");

      try {
        const data = await getPredictionHistory();
        if (!mounted) return;

        const rows = Array.isArray(data?.history)
          ? data.history
          : Array.isArray(data?.predictions)
            ? data.predictions
            : Array.isArray(data)
              ? data
              : [];

        const normalized = rows.map((item, idx) => ({
          id: item.id || idx + 1,
          attendance: item.attendance ?? "-",
          study_hours: item.study_hours ?? item.studyHours ?? "-",
          previous_marks: item.previous_marks ?? item.previousMarks ?? "-",
          assignment_score:
            item.assignment_score ?? item.assignmentScore ?? "-",
          behavior: item.behavior ?? "-",
          predicted_score: Number(
            item.predicted_score ?? item.score ?? item.prediction ?? 0
          ),
          risk_level: item.risk_level ?? item.risk ?? "Low",
          created_at: item.created_at || item.createdAt || "-",
        }));
        setRecords(normalized);
      } catch (err) {
        if (!mounted) return;
        const apiMessage =
          err?.response?.data?.detail || err?.response?.data?.message;
        setError(apiMessage || "Unable to fetch prediction history.");
      } finally {
        if (mounted) setLoading(false);
      }
    };

    loadHistory();
    return () => {
      mounted = false;
    };
  }, []);

  return (
    <section className="page-space">
      <div className="page-head">
        <div>
          <h1>Prediction History</h1>
          <p className="muted-text">Review all previous prediction records.</p>
        </div>
      </div>

      <article className="card">
        {loading && <LoadingSpinner label="Loading history..." />}
        {error && <p className="error-text">{error}</p>}

        {!loading && !error && records.length === 0 && (
          <p className="muted-text">No prediction history found.</p>
        )}

        {!loading && !error && records.length > 0 && (
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>#</th>
                  <th>Attendance</th>
                  <th>Study Hours</th>
                  <th>Previous Marks</th>
                  <th>Assignment</th>
                  <th>Behavior</th>
                  <th>Predicted Score</th>
                  <th>Risk</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {records.map((row) => (
                  <tr key={row.id}>
                    <td>{row.id}</td>
                    <td>{row.attendance}</td>
                    <td>{row.study_hours}</td>
                    <td>{row.previous_marks}</td>
                    <td>{row.assignment_score}</td>
                    <td>{row.behavior}</td>
                    <td>{row.predicted_score.toFixed(2)}</td>
                    <td>
                      <RiskBadge riskLevel={row.risk_level} />
                    </td>
                    <td>{row.created_at}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </article>
    </section>
  );
}

export default HistoryPage;
