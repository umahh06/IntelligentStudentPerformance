import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import AuthCard from "../components/AuthCard";
import LoadingSpinner from "../components/LoadingSpinner";
import { useAuth } from "../context/AuthContext";

function LoginPage() {
  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const { login, isAuthLoading, authMessage, clearAuthMessage } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();

  const from = location.state?.from?.pathname || "/";
  const sessionMessage = error ? "" : location.state?.authMessage || authMessage;

  const clearMessages = () => {
    if (error) {
      setError("");
    }

    if (authMessage) {
      clearAuthMessage();
    }

    if (location.state?.authMessage) {
      navigate(location.pathname, {
        replace: true,
        state: location.state?.from ? { from: location.state.from } : null,
      });
    }
  };

  const onChange = (event) => {
    const { name, value } = event.target;
    clearMessages();
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const onSubmit = async (event) => {
    event.preventDefault();
    clearMessages();

    try {
      await login(form);
      navigate(from, { replace: true });
    } catch (err) {
      const apiMessage =
        err?.response?.data?.detail || err?.response?.data?.message;
      const networkMessage = err?.response
        ? ""
        : "Cannot reach backend. Ensure FastAPI and MongoDB are running.";
      setError(apiMessage || networkMessage || "Login failed. Please check your credentials.");
    }
  };

  return (
    <AuthCard
      title="Welcome Back"
      subtitle="Sign in to access your student prediction dashboard."
      footerText="New user?"
      footerLabel="Create account"
      footerLink="/register"
    >
      <form className="auth-form" onSubmit={onSubmit}>
        <label>
          Email
          <input
            type="email"
            name="email"
            placeholder="you@example.com"
            value={form.email}
            onChange={onChange}
            required
          />
        </label>

        <label>
          Password
          <input
            type="password"
            name="password"
            placeholder="Enter your password"
            value={form.password}
            onChange={onChange}
            required
          />
        </label>

        {(error || sessionMessage) && (
          <p className="error-text">{error || sessionMessage}</p>
        )}

        <button type="submit" className="primary-btn" disabled={isAuthLoading}>
          {isAuthLoading ? "Signing in..." : "Login"}
        </button>

        {isAuthLoading && <LoadingSpinner label="Authenticating..." />}
      </form>

      <p className="muted-text demo-tip">
        Need a quick test? Register first, then login with that account.
      </p>
    </AuthCard>
  );
}

export default LoginPage;
