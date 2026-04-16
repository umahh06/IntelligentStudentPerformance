import { useState } from "react";
import { useNavigate } from "react-router-dom";
import AuthCard from "../components/AuthCard";
import LoadingSpinner from "../components/LoadingSpinner";
import { useAuth } from "../context/AuthContext";

function RegisterPage() {
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    confirmPassword: "",
  });
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const { register, isAuthLoading } = useAuth();
  const navigate = useNavigate();

  const onChange = (event) => {
    const { name, value } = event.target;
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const onSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setSuccess("");

    if (form.password !== form.confirmPassword) {
      setError("Password and confirm password do not match.");
      return;
    }

    try {
      await register({
        username: form.username.trim(),
        email: form.email,
        password: form.password,
      });
      setSuccess("Registration successful. Redirecting to login...");
      setTimeout(() => navigate("/login"), 1200);
    } catch (err) {
      const apiMessage =
        err?.response?.data?.detail || err?.response?.data?.message;
      const networkMessage = err?.response
        ? ""
        : "Cannot reach backend. Ensure FastAPI and MongoDB are running.";
      setError(apiMessage || networkMessage || "Registration failed. Please try again.");
    }
  };

  return (
    <AuthCard
      title="Create Account"
      subtitle="Start tracking student performance with AI-powered predictions."
      footerText="Already have an account?"
      footerLabel="Login"
      footerLink="/login"
    >
      <form className="auth-form" onSubmit={onSubmit}>
        <label>
          Username
          <input
            type="text"
            name="username"
            placeholder="Enter username"
            value={form.username}
            onChange={onChange}
            required
          />
        </label>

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
            placeholder="Create password"
            value={form.password}
            onChange={onChange}
            required
            minLength={6}
          />
        </label>

        <label>
          Confirm Password
          <input
            type="password"
            name="confirmPassword"
            placeholder="Confirm password"
            value={form.confirmPassword}
            onChange={onChange}
            required
            minLength={6}
          />
        </label>

        {error && <p className="error-text">{error}</p>}
        {success && <p className="success-text">{success}</p>}

        <button type="submit" className="primary-btn" disabled={isAuthLoading}>
          {isAuthLoading ? "Creating account..." : "Register"}
        </button>

        {isAuthLoading && <LoadingSpinner label="Creating account..." />}
      </form>
    </AuthCard>
  );
}

export default RegisterPage;
