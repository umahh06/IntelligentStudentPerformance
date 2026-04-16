import { useMemo } from "react";
import { Link, useLocation } from "react-router-dom";
import RiskBadge from "../components/RiskBadge";

function parseSavedPrediction() {
  const raw = localStorage.getItem("latestPrediction");
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

function PredictionResultPage() {
  const location = useLocation();

  const result = useMemo(
    () => location.state?.result || parseSavedPrediction(),
    [location.state]
  );

  if (!result) {
    return (
      <section className="page-space">
        <article className="card empty-state">
          <h2>No Prediction Found</h2>
          <p className="muted-text">
            Create a new prediction to view predicted score and risk level.
          </p>
          <Link to="/predict" className="primary-btn inline-action">
            Create Prediction
          </Link>
        </article>
      </section>
    );
  }

  const predictedScore = Number(
    result.predicted_score ?? result.score ?? result.prediction ?? 0
  );
  const riskLevel = result.risk_level || result.risk || "Low";
  const recommendation =
    result.recommendation ||
    "Maintain consistent attendance and study habits for improvement.";

  return (
    <section className="page-space">
      <div className="page-head">
        <div>
          <h1>Prediction Result</h1>
          <p className="muted-text">
            Generated from the latest student input data.
          </p>
        </div>
      </div>

      <article className="card result-card">
        <div className="result-grid">
          <div>
            <p className="muted-text">Predicted Score</p>
            <h2 className="result-score">{predictedScore.toFixed(2)}</h2>
          </div>

          <div>
            <p className="muted-text">Risk Level</p>
            <RiskBadge riskLevel={riskLevel} />
          </div>
        </div>

        <div className="recommendation-box">
          <h3>Recommendation</h3>
          <p>{recommendation}</p>
        </div>

        <div className="form-actions">
          <Link to="/predict" className="primary-btn inline-action">
            New Prediction
          </Link>
          <Link to="/history" className="ghost-btn inline-action">
            View History
          </Link>
        </div>
      </article>
    </section>
  );
}

export default PredictionResultPage;
