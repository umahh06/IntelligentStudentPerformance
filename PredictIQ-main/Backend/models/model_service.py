from pathlib import Path
from typing import Any

import joblib
import numpy as np

from utils.config import settings
from utils.preprocessing import prepare_input_dataframe, preprocess_dataframe


class ModelService:
    def __init__(self, model_path: str, preprocessor_path: str) -> None:
        self.model_path = Path(model_path)
        self.preprocessor_path = Path(preprocessor_path)
        self.model = None
        self.preprocessor = None

    def _load_artifacts(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(f"Model file not found: {self.model_path}")
        if not self.preprocessor_path.exists():
            raise FileNotFoundError(f"Preprocessor file not found: {self.preprocessor_path}")

        if self.model is None:
            try:
                from tensorflow.keras.models import load_model
            except ImportError as exc:
                raise RuntimeError(
                    "TensorFlow is not installed in the current environment. "
                    "Use the scikit-learn endpoint `/api/predict-student-performance` "
                    "or install TensorFlow on a compatible Python version (<= 3.13)."
                ) from exc

            # Inference does not require training configuration; compile=False avoids
            # deserialization issues when Keras versions differ.
            self.model = load_model(self.model_path, compile=False)
        if self.preprocessor is None:
            self.preprocessor = joblib.load(self.preprocessor_path)

    @staticmethod
    def _risk_and_recommendation(score: float) -> tuple[str, str]:
        if score >= 75:
            return "low", "Keep up the good work and maintain consistent study habits."
        if score >= 50:
            return "medium", "Revise weak topics and increase focused study time each week."
        return "high", "Arrange mentoring support, monitor attendance, and follow a remedial plan."

    def predict(self, payload: dict[str, Any]) -> dict[str, Any]:
        self._load_artifacts()

        df = prepare_input_dataframe(payload)
        model_input = preprocess_dataframe(df, self.preprocessor)
        prediction = self.model.predict(model_input, verbose=0)

        predicted_score = float(np.clip(prediction.reshape(-1)[0], 0.0, 100.0))
        risk_level, recommendation = self._risk_and_recommendation(predicted_score)
        predicted_status = "pass" if predicted_score >= 40 else "fail"

        return {
            "predicted_score": round(predicted_score, 2),
            "predicted_status": predicted_status,
            "risk_level": risk_level,
            "recommendation": recommendation,
            "model_used": "ANN (.h5)",
        }


_model_service = ModelService(
    model_path=settings.model_path,
    preprocessor_path=settings.preprocessor_path,
)


def get_model_service() -> ModelService:
    return _model_service
