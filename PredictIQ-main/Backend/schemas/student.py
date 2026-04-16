from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class StudentInput(BaseModel):
    attendance: float | None = Field(
        default=None,
        ge=0,
        le=100,
        description="Student attendance percentage.",
    )
    study_hours: float | None = Field(
        default=None,
        ge=0,
        le=24,
        description="Average daily study hours.",
    )
    previous_marks: float | None = Field(
        default=None,
        ge=0,
        le=100,
        description="Previous exam marks.",
    )
    assignment_score: float | None = Field(
        default=None,
        ge=0,
        le=100,
        description="Average assignment score.",
    )
    behavior: Literal["good", "average", "poor"] | None = Field(
        default=None,
        description="Class behavior category.",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "attendance": 89.5,
                    "study_hours": 3.8,
                    "previous_marks": 78,
                    "assignment_score": 81,
                    "behavior": "good",
                },
                {
                    "attendance": 60,
                    "study_hours": 1.5,
                    "previous_marks": 45,
                    "assignment_score": None,
                    "behavior": "average",
                },
            ]
        }
    )


class StudentPerformanceInput(BaseModel):
    attendance: float = Field(
        ...,
        ge=0,
        le=100,
        description="Student attendance percentage.",
    )
    internal_marks: float = Field(
        ...,
        ge=0,
        le=100,
        description="Average internal assessment marks.",
    )
    study_hours: float = Field(
        ...,
        ge=0,
        le=24,
        description="Average daily study hours.",
    )
    previous_scores: float = Field(
        ...,
        ge=0,
        le=100,
        description="Average of previous exam scores.",
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "attendance": 85.0,
                    "internal_marks": 78.0,
                    "study_hours": 3.5,
                    "previous_scores": 74.0,
                }
            ]
        }
    )
