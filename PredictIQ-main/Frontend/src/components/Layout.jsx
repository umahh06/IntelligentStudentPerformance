import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const navItems = [
  { to: "/", label: "Dashboard" },
  { to: "/predict", label: "New Prediction" },
  { to: "/prediction-result", label: "Result" },
  { to: "/history", label: "History" },
];

function Layout({ children }) {
  const { user, logout } = useAuth();
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const navigate = useNavigate();

  const onLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <div className="app-shell">
      <aside className={`sidebar ${isSidebarOpen ? "open" : ""}`}>
        <Link to="/" className="brand" onClick={() => setIsSidebarOpen(false)}>
          <span className="brand-dot" />
          PredictIQ
        </Link>

        <nav className="nav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `nav-link ${isActive ? "active" : ""}`
              }
              onClick={() => setIsSidebarOpen(false)}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="sidebar-footer">
          <p className="muted-text">Signed in as</p>
          <p className="user-email">{user?.email || "student@example.com"}</p>
        </div>
      </aside>

      {isSidebarOpen && (
        <button
          className="backdrop"
          onClick={() => setIsSidebarOpen(false)}
          aria-label="Close sidebar"
        />
      )}

      <div className="main-region">
        <header className="topbar">
          <button
            type="button"
            className="menu-btn"
            onClick={() => setIsSidebarOpen((prev) => !prev)}
          >
            Menu
          </button>
          <div className="topbar-actions">
            <div className="welcome-chip">Hi, {user?.name || "Student"}</div>
            <button type="button" className="ghost-btn" onClick={onLogout}>
              Logout
            </button>
          </div>
        </header>

        <main className="content">{children}</main>
      </div>
    </div>
  );
}

export default Layout;
