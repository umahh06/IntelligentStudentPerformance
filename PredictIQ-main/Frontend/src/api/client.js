import axios from "axios";

export const AUTH_UNAUTHORIZED_EVENT = "auth:unauthorized";

const normalizeBaseUrl = (value) => {
  const trimmed = (value || "").replace(/\/+$/, "");
  if (!trimmed) return "http://127.0.0.1:8000/api";
  return /\/api$/i.test(trimmed) ? trimmed : `${trimmed}/api`;
};

const isAuthRequest = (url = "") => /\/auth\/(login|register|me)$/i.test(url);

const API_BASE_URL = normalizeBaseUrl(import.meta.env.VITE_API_BASE_URL);

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (
      error?.response?.status === 401 &&
      !isAuthRequest(error?.config?.url) &&
      typeof window !== "undefined"
    ) {
      window.dispatchEvent(
        new CustomEvent(AUTH_UNAUTHORIZED_EVENT, {
          detail: {
            message:
              error?.response?.data?.detail ||
              "Your session expired. Please log in again.",
          },
        })
      );
    }

    return Promise.reject(error);
  }
);

export default apiClient;
