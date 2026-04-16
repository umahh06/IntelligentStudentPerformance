from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from database.mongodb import get_prediction_collection
from models.model_service import get_model_service
from schemas.prediction import (
    FlatPredictionHistoryItem,
    PredictionHistoryItem,
    PredictionHistoryResponse,
    PredictionResponse,
    StudentPerformancePredictionResponse,
)
from schemas.student import StudentInput, StudentPerformanceInput
from services.prediction_service import get_prediction_service
from utils.security import get_current_user

router = APIRouter(prefix="/predict", tags=["Prediction"])
compat_router = APIRouter(prefix="/predictions", tags=["Prediction"])
student_performance_router = APIRouter(tags=["Prediction"])


def _to_prediction_history_item(item: dict[str, Any]) -> PredictionHistoryItem:
    return PredictionHistoryItem(
        id=str(item["_id"]),
        user_id=item["user_id"],
        input_data=StudentInput(**item["input_data"]),
        predicted_score=item["predicted_score"],
        predicted_status=item["predicted_status"],
        risk_level=item["risk_level"],
        recommendation=item["recommendation"],
        created_at=item["created_at"],
    )


def _to_flat_prediction_history_item(item: dict[str, Any]) -> FlatPredictionHistoryItem:
    input_data = item.get("input_data") or {}
    return FlatPredictionHistoryItem(
        id=str(item["_id"]),
        attendance=input_data.get("attendance"),
        study_hours=input_data.get("study_hours"),
        previous_marks=input_data.get("previous_marks"),
        assignment_score=input_data.get("assignment_score"),
        behavior=input_data.get("behavior"),
        predicted_score=item["predicted_score"],
        predicted_status=item["predicted_status"],
        risk_level=item["risk_level"],
        recommendation=item["recommendation"],
        created_at=item["created_at"],
    )


async def _predict_and_store(
    payload: StudentInput,
    current_user: dict[str, Any],
) -> PredictionResponse:
    model_service = get_model_service()
    try:
        prediction_result = model_service.predict(payload.model_dump())
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail=f"{exc}. Generate artifacts with `python utils/train_model.py`.",
        )
    except RuntimeError as exc:
        if "TensorFlow is not installed" not in str(exc):
            raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}")

        # Fall back to the scikit-learn pipeline when TensorFlow is unavailable
        # in the current Python environment. The service accepts the same
        # frontend payload via feature aliases such as assignment_score and
        # previous_marks.
        prediction_service = get_prediction_service()
        try:
            prediction_result = prediction_service.predict(payload.model_dump())
        except FileNotFoundError as fallback_exc:
            raise HTTPException(
                status_code=500,
                detail=f"{fallback_exc}. Train and save the model with `python -m ml.train`.",
            )
        except ValueError as fallback_exc:
            raise HTTPException(status_code=400, detail=str(fallback_exc))
        except Exception as fallback_exc:
            raise HTTPException(
                status_code=500,
                detail=f"Prediction failed: {fallback_exc}",
            )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}")

    history_document = {
        "user_id": str(current_user["_id"]),
        "input_data": payload.model_dump(),
        "predicted_score": prediction_result["predicted_score"],
        "predicted_status": prediction_result["predicted_status"],
        "risk_level": prediction_result["risk_level"],
        "recommendation": prediction_result["recommendation"],
        "created_at": datetime.now(timezone.utc),
    }
    await get_prediction_collection().insert_one(history_document)
    return PredictionResponse(**prediction_result)


@router.post("/", response_model=PredictionResponse)
@router.post("", response_model=PredictionResponse, include_in_schema=False)
async def predict_student_performance_ann(
    payload: StudentInput,
    current_user: dict[str, Any] = Depends(get_current_user),
) -> PredictionResponse:
    return await _predict_and_store(payload, current_user)


@student_performance_router.post(
    "/predict-student-performance",
    response_model=StudentPerformancePredictionResponse,
)
async def predict_student_performance(
    payload: StudentPerformanceInput,
    current_user: dict[str, Any] = Depends(get_current_user),
) -> StudentPerformancePredictionResponse:
    prediction_service = get_prediction_service()
    try:
        prediction_result = prediction_service.predict(payload.model_dump())
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail=f"{exc}. Train and save the model with `python -m ml.train`.",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {exc}")

    history_document = {
        "user_id": str(current_user["_id"]),
        "input_data": payload.model_dump(),
        "predicted_score": prediction_result["predicted_score"],
        "predicted_status": prediction_result["predicted_status"],
        "risk_level": prediction_result["risk_level"],
        "recommendation": prediction_result["recommendation"],
        "model_used": prediction_result["model_used"],
        "created_at": datetime.now(timezone.utc),
    }
    await get_prediction_collection().insert_one(history_document)
    return StudentPerformancePredictionResponse(**prediction_result)


@router.get("/history", response_model=list[PredictionHistoryItem])
async def get_prediction_history(
    limit: int = Query(default=20, ge=1, le=200),
    current_user: dict[str, Any] = Depends(get_current_user),
) -> list[PredictionHistoryItem]:
    cursor = (
        get_prediction_collection()
        .find({"user_id": str(current_user["_id"])})
        .sort("created_at", -1)
        .limit(limit)
    )
    records = await cursor.to_list(length=limit)
    return [_to_prediction_history_item(item) for item in records]


@compat_router.get("/history", response_model=PredictionHistoryResponse)
async def get_prediction_history_compat(
    limit: int = Query(default=20, ge=1, le=200),
    current_user: dict[str, Any] = Depends(get_current_user),
) -> PredictionHistoryResponse:
    cursor = (
        get_prediction_collection()
        .find({"user_id": str(current_user["_id"])})
        .sort("created_at", -1)
        .limit(limit)
    )
    records = await cursor.to_list(length=limit)
    return PredictionHistoryResponse(
        history=[_to_flat_prediction_history_item(item) for item in records]
    )
