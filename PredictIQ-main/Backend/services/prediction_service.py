from __future__ import annotations

from pathlib import Path
from threading import Lock
from typing import Any

import joblib
import numpy as np
from sklearn.pipeline import Pipeline

from ml.model import FEATURE_COLUMNS, prepare_inference_dataframe
from utils.config import settings


class PredictionService:
    def __init__(self, model_artifact_path: str, pass_threshold: float) -> None:
        self.model_artifact_path = Path(model_artifact_path)
        self.pass_threshold = float(pass_threshold)
        self._artifact: dict[str, Any] | None = None
        self._lock = Lock()

    def _load_artifact(self) -> dict[str, Any]:
        if self._artifact is not None:
            return self._artifact

        with self._lock:
            if self._artifact is None:
                if not self.model_artifact_path.exists():
                    raise FileNotFoundError(
                        f"Trained model artifact not found at '{self.model_artifact_path}'"
                    )

                artifact = joblib.load(self.model_artifact_path)
                if not isinstance(artifact, dict) or "pipeline" not in artifact:
                    raise ValueError(
                        "Model artifact is invalid. Retrain the model using `python -m ml.train`."
                    )
                self._artifact = artifact

        return self._artifact

    @staticmethod
    def _risk_and_recommendation(score: float) -> tuple[str, str]:
        if score >= 75:
            return "low", "Student is on track. Maintain consistent study habits."
        if score >= 50:
            return "medium", "Student needs focused revision and closer progress tracking."
        return "high", "Student needs immediate intervention, mentoring, and structured support."

    def predict(self, payload: dict[str, Any]) -> dict[str, Any]:
        artifact = self._load_artifact()
        pipeline = artifact["pipeline"]
        if not isinstance(pipeline, Pipeline):
            raise ValueError("Loaded model pipeline is not valid.")

        inference_frame = prepare_inference_dataframe(payload)
        missing_features = [
            feature for feature in FEATURE_COLUMNS if bool(inference_frame[feature].isna().iloc[0])
        ]
        if missing_features:
            raise ValueError(f"Missing required input fields: {', '.join(missing_features)}")

        raw_prediction = pipeline.predict(inference_frame)
        predicted_score = float(np.clip(raw_prediction.reshape(-1)[0], 0.0, 100.0))
        predicted_status = "pass" if predicted_score >= self.pass_threshold else "fail"
        risk_level, recommendation = self._risk_and_recommendation(predicted_score)

        return {
            "predicted_score": round(predicted_score, 2),
            "predicted_status": predicted_status,
            "risk_level": risk_level,
            "recommendation": recommendation,
            "pass_threshold": self.pass_threshold,
            "model_used": artifact.get("model_type", "Scikit-learn Pipeline"),
        }


_prediction_service = PredictionService(
    model_artifact_path=settings.ml_model_artifact_path,
    pass_threshold=settings.prediction_pass_threshold,
)


def get_prediction_service() -> PredictionService:
    return _prediction_service
