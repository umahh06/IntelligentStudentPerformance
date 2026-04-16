import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getCurrentUser, loginUser, registerUser } from "../api/authApi";
import { AUTH_UNAUTHORIZED_EVENT } from "../api/client";

const AuthContext = createContext(null);
const SESSION_EXPIRED_MESSAGE = "Your session expired. Please log in again.";

const normalizeUser = (user) => {
  if (!user) return null;

  return {
    ...user,
    id: user.id || user._id || "",
    username: user.username || user.name || "",
    name: user.name || user.username || user.email || "Student",
    email: user.email || "",
  };
};

const clearStoredSession = () => {
  localStorage.removeItem("token");
  localStorage.removeItem("user");
  localStorage.removeItem("latestPrediction");
};

const parseStoredUser = () => {
  const rawUser = localStorage.getItem("user");
  if (!rawUser) return null;
  try {
    return normalizeUser(JSON.parse(rawUser));
  } catch {
    return null;
  }
};

export function AuthProvider({ children }) {
  const navigate = useNavigate();
  const [user, setUser] = useState(parseStoredUser);
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [isAuthLoading, setIsAuthLoading] = useState(false);
  const [isSessionLoading, setIsSessionLoading] = useState(
    Boolean(localStorage.getItem("token"))
  );
  const [authMessage, setAuthMessage] = useState("");

  useEffect(() => {
    let isMounted = true;

    const restoreSession = async () => {
      if (!token) {
        setIsSessionLoading(false);
        return;
      }

      setIsSessionLoading(true);

      try {
        const currentUser = await getCurrentUser();
        if (!isMounted) return;

        const normalizedUser = normalizeUser(currentUser);
        localStorage.setItem("user", JSON.stringify(normalizedUser));
        setUser(normalizedUser);
        setAuthMessage("");
      } catch (error) {
        if (!isMounted) return;

        clearStoredSession();
        setToken(null);
        setUser(null);

        if (error?.response?.status === 401) {
          setAuthMessage(SESSION_EXPIRED_MESSAGE);
          navigate("/login", {
            replace: true,
            state: { authMessage: SESSION_EXPIRED_MESSAGE },
          });
        }
      } finally {
        if (isMounted) {
          setIsSessionLoading(false);
        }
      }
    };

    restoreSession();

    return () => {
      isMounted = false;
    };
  }, [token, navigate]);

  useEffect(() => {
    if (typeof window === "undefined") {
      return undefined;
    }

    const handleUnauthorized = (event) => {
      const message = event.detail?.message || SESSION_EXPIRED_MESSAGE;

      clearStoredSession();
      setToken(null);
      setUser(null);
      setIsSessionLoading(false);
      setAuthMessage(message);
      navigate("/login", {
        replace: true,
        state: { authMessage: message },
      });
    };

    window.addEventListener(AUTH_UNAUTHORIZED_EVENT, handleUnauthorized);

    return () => {
      window.removeEventListener(AUTH_UNAUTHORIZED_EVENT, handleUnauthorized);
    };
  }, [navigate]);

  const login = async (credentials) => {
    setIsAuthLoading(true);
    setAuthMessage("");
    try {
      const response = await loginUser(credentials);
      const authToken = response.access_token || response.token;
      const loggedInUser = normalizeUser(response.user || {
        name: response.name || "Student",
        email: credentials.email || credentials.username || "",
      });

      if (!authToken) {
        throw new Error("Login did not return an access token.");
      }

      setIsSessionLoading(true);
      localStorage.setItem("token", authToken);
      setToken(authToken);
      localStorage.setItem("user", JSON.stringify(loggedInUser));
      setUser(loggedInUser);
      return response;
    } catch (error) {
      clearStoredSession();
      setToken(null);
      setUser(null);
      setIsSessionLoading(false);
      throw error;
    } finally {
      setIsAuthLoading(false);
    }
  };

  const register = async (payload) => {
    setIsAuthLoading(true);
    setAuthMessage("");
    try {
      const response = await registerUser(payload);
      return response;
    } finally {
      setIsAuthLoading(false);
    }
  };

  const logout = () => {
    clearStoredSession();
    setToken(null);
    setUser(null);
    setAuthMessage("");
    setIsSessionLoading(false);
  };

  const clearAuthMessage = () => {
    setAuthMessage("");
  };

  const value = useMemo(
    () => ({
      user,
      token,
      isAuthenticated: Boolean(token),
      isAuthLoading,
      isSessionLoading,
      authMessage,
      login,
      register,
      logout,
      clearAuthMessage,
    }),
    [user, token, isAuthLoading, isSessionLoading, authMessage]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};
