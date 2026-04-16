import apiClient from "./client";

export const getDashboardSummary = async () => {
  const { data } = await apiClient.get("/dashboard/summary");
  return data;
};

export const getDashboardTrends = async () => {
  const { data } = await apiClient.get("/dashboard/trends");
  return data;
};

export const createPrediction = async (payload) => {
  const { data } = await apiClient.post("/predict", payload);
  return data;
};

export const getPredictionHistory = async () => {
  const { data } = await apiClient.get("/predictions/history");
  return data;
};
