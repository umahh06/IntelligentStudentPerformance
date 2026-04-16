from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from schemas.student import StudentInput


class PredictionResponse(BaseModel):
    predicted_score: float = Field(description="Predicted performance score (0-100).")
    predicted_status: Literal["pass", "fail"]
    risk_level: Literal["low", "medium", "high"]
    recommendation: str
    model_used: str


class StudentPerformancePredictionResponse(BaseModel):
    predicted_score: float = Field(description="Predicted student score (0-100).")
    predicted_status: Literal["pass", "fail"]
    risk_level: Literal["low", "medium", "high"]
    recommendation: str
    pass_threshold: float
    model_used: str


class PredictionHistoryItem(BaseModel):
    id: str
    user_id: str
    input_data: StudentInput
    predicted_score: float
    predicted_status: Literal["pass", "fail"]
    risk_level: Literal["low", "medium", "high"]
    recommendation: str
    created_at: datetime


class FlatPredictionHistoryItem(BaseModel):
    id: str
    attendance: float | None = None
    study_hours: float | None = None
    previous_marks: float | None = None
    assignment_score: float | None = None
    behavior: Literal["good", "average", "poor"] | None = None
    predicted_score: float
    predicted_status: Literal["pass", "fail"]
    risk_level: Literal["low", "medium", "high"]
    recommendation: str
    created_at: datetime


class PredictionHistoryResponse(BaseModel):
    history: list[FlatPredictionHistoryItem]


class RiskDistribution(BaseModel):
    low: int = 0
    medium: int = 0
    high: int = 0


class DashboardSummaryResponse(BaseModel):
    total_predictions: int = 0
    average_score: float = 0.0
    risk_distribution: RiskDistribution = Field(default_factory=RiskDistribution)


class DashboardTrendPoint(BaseModel):
    label: str
    score: float


class DashboardComparisonPoint(BaseModel):
    name: str
    predicted: float
    average: float


class DashboardTrendsResponse(BaseModel):
    performance_trends: list[DashboardTrendPoint]
    comparison: list[DashboardComparisonPoint]
