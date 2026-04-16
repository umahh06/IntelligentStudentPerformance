from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Query

from database.mongodb import get_prediction_collection
from schemas.prediction import (
    DashboardComparisonPoint,
    DashboardSummaryResponse,
    DashboardTrendPoint,
    DashboardTrendsResponse,
    RiskDistribution,
)
from utils.security import get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


def _to_float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _round_score(value: Any) -> float:
    return round(_to_float(value), 2)


@router.get("/summary", response_model=DashboardSummaryResponse)
async def get_dashboard_summary(
    current_user: dict[str, Any] = Depends(get_current_user),
) -> DashboardSummaryResponse:
    pipeline = [
        {"$match": {"user_id": str(current_user["_id"])}},
        {
            "$group": {
                "_id": None,
                "total_predictions": {"$sum": 1},
                "average_score": {"$avg": "$predicted_score"},
                "low": {"$sum": {"$cond": [{"$eq": ["$risk_level", "low"]}, 1, 0]}},
                "medium": {"$sum": {"$cond": [{"$eq": ["$risk_level", "medium"]}, 1, 0]}},
                "high": {"$sum": {"$cond": [{"$eq": ["$risk_level", "high"]}, 1, 0]}},
            }
        },
    ]
    result = await get_prediction_collection().aggregate(pipeline).to_list(length=1)
    if not result:
        return DashboardSummaryResponse()

    summary = result[0]
    return DashboardSummaryResponse(
        total_predictions=int(summary.get("total_predictions", 0)),
        average_score=_round_score(summary.get("average_score", 0)),
        risk_distribution=RiskDistribution(
            low=int(summary.get("low", 0)),
            medium=int(summary.get("medium", 0)),
            high=int(summary.get("high", 0)),
        ),
    )


@router.get("/trends", response_model=DashboardTrendsResponse)
async def get_dashboard_trends(
    limit: int = Query(default=8, ge=1, le=50),
    current_user: dict[str, Any] = Depends(get_current_user),
) -> DashboardTrendsResponse:
    collection = get_prediction_collection()
    records = await (
        collection.find({"user_id": str(current_user["_id"])})
        .sort("created_at", -1)
        .limit(limit)
        .to_list(length=limit)
    )
    records = list(reversed(records))

    performance_trends: list[DashboardTrendPoint] = []
    for item in records:
        created_at = item.get("created_at")
        if isinstance(created_at, datetime):
            label = created_at.strftime("%d %b")
        else:
            label = str(created_at)
        performance_trends.append(
            DashboardTrendPoint(
                label=label,
                score=_round_score(item.get("predicted_score", 0)),
            )
        )

    def _avg_from_user_records(metric: str) -> float:
        values: list[float] = []
        for item in records:
            input_data = item.get("input_data") or {}
            value = input_data.get(metric)
            if value is None:
                continue
            values.append(_to_float(value))
        if not values:
            return 0.0
        return round(sum(values) / len(values), 2)

    cohort_pipeline = [
        {
            "$group": {
                "_id": None,
                "attendance": {"$avg": "$input_data.attendance"},
                "study_hours": {"$avg": "$input_data.study_hours"},
                "previous_marks": {"$avg": "$input_data.previous_marks"},
                "assignment_score": {"$avg": "$input_data.assignment_score"},
            }
        }
    ]
    cohort_result = await collection.aggregate(cohort_pipeline).to_list(length=1)
    cohort = cohort_result[0] if cohort_result else {}

    metric_definitions = [
        ("Attendance", "attendance"),
        ("Study Hours", "study_hours"),
        ("Previous Marks", "previous_marks"),
        ("Assignment Score", "assignment_score"),
    ]
    comparison = [
        DashboardComparisonPoint(
            name=label,
            predicted=_avg_from_user_records(metric),
            average=_round_score(cohort.get(metric, 0)),
        )
        for label, metric in metric_definitions
    ]

    return DashboardTrendsResponse(
        performance_trends=performance_trends,
        comparison=comparison,
    )
