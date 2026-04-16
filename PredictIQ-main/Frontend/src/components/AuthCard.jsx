import { Link } from "react-router-dom";

function AuthCard({ title, subtitle, footerLabel, footerLink, footerText, children }) {
  return (
    <div className="auth-page">
      <div className="auth-glow auth-glow-a" />
      <div className="auth-glow auth-glow-b" />
      <section className="auth-card">
        <h1>{title}</h1>
        <p className="muted-text">{subtitle}</p>
        {children}
        <p className="auth-footer">
          {footerText} <Link to={footerLink}>{footerLabel}</Link>
        </p>
      </section>
    </div>
  );
}

export default AuthCard;
