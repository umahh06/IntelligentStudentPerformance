import apiClient from "./client";

export const loginUser = async (credentials) => {
  const formData = new URLSearchParams();
  formData.append("username", credentials.username || credentials.email || "");
  formData.append("password", credentials.password || "");

  const { data } = await apiClient.post("/auth/login", formData, {
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
  });
  return data;
};

export const registerUser = async (payload) => {
  const { data } = await apiClient.post("/auth/register", payload);
  return data;
};

export const getCurrentUser = async () => {
  const { data } = await apiClient.get("/auth/me");
  return data;
};
