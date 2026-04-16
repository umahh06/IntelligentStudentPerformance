import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createPrediction } from "../api/predictionApi";
import LoadingSpinner from "../components/LoadingSpinner";

const initialState = {
  attendance: "",
  study_hours: "",
  previous_marks: "",
  assignment_score: "",
  behavior: "good",
};

function StudentFormPage() {
  const [form, setForm] = useState(initialState);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const onChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const onSubmit = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");

    const payload = {
      attendance: Number(form.attendance),
      study_hours: Number(form.study_hours),
      previous_marks: Number(form.previous_marks),
      assignment_score: Number(form.assignment_score),
      behavior: form.behavior,
    };

    try {
      const result = await createPrediction(payload);
      localStorage.setItem("latestPrediction", JSON.stringify(result));
      navigate("/prediction-result", {
        state: { result },
      });
    } catch (err) {
      const details = err?.response?.data?.details;
      const firstDetail =
        Array.isArray(details) && details.length > 0 ? details[0] : null;
      const fieldPath =
        Array.isArray(firstDetail?.loc) && firstDetail.loc.length > 0
          ? firstDetail.loc[firstDetail.loc.length - 1]
          : null;
      const fieldError =
        firstDetail && fieldPath
          ? `${String(fieldPath).replaceAll("_", " ")}: ${firstDetail.msg}`
          : "";

      const apiMessage =
        fieldError ||
        err?.response?.data?.message ||
        err?.response?.data?.detail;

      setError(apiMessage || "Prediction request failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="page-space">
      <div className="page-head">
        <div>
          <h1>Student Input Form</h1>
          <p className="muted-text">
            Enter student details to generate an intelligent prediction.
          </p>
        </div>
      </div>

      <article className="card">
        <form className="form-grid" onSubmit={onSubmit}>
          <label>
            Attendance (%)
            <input
              type="number"
              min="0"
              max="100"
              name="attendance"
              value={form.attendance}
              onChange={onChange}
              required
            />
          </label>

          <label>
            Study Hours (per day)
            <input
              type="number"
              min="0"
              max="24"
              name="study_hours"
              value={form.study_hours}
              onChange={onChange}
              required
            />
          </label>

          <label>
            Previous Marks
            <input
              type="number"
              min="0"
              max="100"
              name="previous_marks"
              value={form.previous_marks}
              onChange={onChange}
              required
            />
          </label>

          <label>
            Assignment Score
            <input
              type="number"
              min="0"
              max="100"
              name="assignment_score"
              value={form.assignment_score}
              onChange={onChange}
              required
            />
          </label>

          <label>
            Behavior
            <select name="behavior" value={form.behavior} onChange={onChange}>
              <option value="good">Good</option>
              <option value="average">Average</option>
              <option value="poor">Poor</option>
            </select>
          </label>

          <div className="form-actions">
            <button className="primary-btn" type="submit" disabled={loading}>
              {loading ? "Predicting..." : "Submit for Prediction"}
            </button>
            <button
              className="ghost-btn"
              type="button"
              onClick={() => setForm(initialState)}
              disabled={loading}
            >
              Reset
            </button>
          </div>
        </form>

        {loading && <LoadingSpinner label="Calling prediction API..." />}
        {error && <p className="error-text">{error}</p>}
      </article>
    </section>
  );
}

export default StudentFormPage;
