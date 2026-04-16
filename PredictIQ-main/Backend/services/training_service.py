from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

import joblib
import numpy as np
import pandas as pd
from pymongo import MongoClient
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

from ml.model import FEATURE_COLUMNS, TARGET_COLUMN, build_training_pipeline, prepare_training_dataframe
from utils.config import settings

DatasetSource = Literal["csv", "mongodb"]


class DatasetLoadError(RuntimeError):
    """Raised when model training data cannot be loaded."""


class ModelTrainingError(RuntimeError):
    """Raised when model training fails."""


@dataclass(slots=True)
class TrainingMetrics:
    train_size: int
    test_size: int
    mae: float
    rmse: float
    r2: float

    def to_dict(self) -> dict[str, float | int]:
        values = asdict(self)
        values["mae"] = round(float(values["mae"]), 4)
        values["rmse"] = round(float(values["rmse"]), 4)
        values["r2"] = round(float(values["r2"]), 4)
        return values


class TrainingService:
    def __init__(
        self,
        dataset_csv_path: str,
        model_artifact_path: str,
        dataset_source: DatasetSource,
        mongodb_uri: str,
        mongodb_db_name: str,
        mongodb_collection: str,
        random_state: int = 42,
        test_size: float = 0.2,
    ) -> None:
        self.dataset_csv_path = Path(dataset_csv_path)
        self.model_artifact_path = Path(model_artifact_path)
        self.dataset_source = dataset_source
        self.mongodb_uri = mongodb_uri
        self.mongodb_db_name = mongodb_db_name
        self.mongodb_collection = mongodb_collection
        self.random_state = random_state
        self.test_size = test_size

    def _load_from_csv(self) -> pd.DataFrame:
        if not self.dataset_csv_path.exists():
            raise DatasetLoadError(f"CSV dataset not found: {self.dataset_csv_path}")

        try:
            dataframe = pd.read_csv(self.dataset_csv_path)
        except Exception as exc:
            raise DatasetLoadError(f"Failed to read CSV dataset: {exc}") from exc

        return prepare_training_dataframe(dataframe)

    def _load_from_mongodb(self) -> pd.DataFrame:
        try:
            with MongoClient(self.mongodb_uri, serverSelectionTimeoutMS=10_000) as client:
                database = client[self.mongodb_db_name]
                records = list(database[self.mongodb_collection].find({}, {"_id": 0}))
        except Exception as exc:
            raise DatasetLoadError(f"Failed to load MongoDB dataset: {exc}") from exc

        if not records:
            raise DatasetLoadError(
                "No records found in MongoDB training collection "
                f"'{self.mongodb_db_name}.{self.mongodb_collection}'."
            )

        return prepare_training_dataframe(pd.DataFrame(records))

    def load_dataset(self, source: DatasetSource | None = None) -> pd.DataFrame:
        selected_source = (source or self.dataset_source).lower()
        if selected_source == "csv":
            return self._load_from_csv()
        if selected_source == "mongodb":
            return self._load_from_mongodb()
        raise DatasetLoadError("Unsupported dataset source. Use 'csv' or 'mongodb'.")

    def train_model(self, dataframe: pd.DataFrame) -> tuple[Any, TrainingMetrics]:
        if len(dataframe) < 8:
            raise ModelTrainingError("At least 8 rows are required to train the model reliably.")

        features = dataframe[FEATURE_COLUMNS]
        target = dataframe[TARGET_COLUMN].astype(float)

        X_train, X_test, y_train, y_test = train_test_split(
            features,
            target,
            test_size=self.test_size,
            random_state=self.random_state,
        )

        pipeline = build_training_pipeline(random_state=self.random_state)

        try:
            pipeline.fit(X_train, y_train)
        except Exception as exc:
            raise ModelTrainingError(f"Model fitting failed: {exc}") from exc

        predictions = pipeline.predict(X_test)
        metrics = TrainingMetrics(
            train_size=len(X_train),
            test_size=len(X_test),
            mae=mean_absolute_error(y_test, predictions),
            rmse=float(np.sqrt(mean_squared_error(y_test, predictions))),
            r2=r2_score(y_test, predictions),
        )
        return pipeline, metrics

    def save_model(self, pipeline: Any, metrics: TrainingMetrics, source: DatasetSource) -> None:
        self.model_artifact_path.parent.mkdir(parents=True, exist_ok=True)

        artifact = {
            "pipeline": pipeline,
            "feature_columns": FEATURE_COLUMNS,
            "target_column": TARGET_COLUMN,
            "model_type": "RandomForestRegressor",
            "created_at": datetime.now(timezone.utc).isoformat(),
            "dataset_source": source,
            "metrics": metrics.to_dict(),
        }

        try:
            joblib.dump(artifact, self.model_artifact_path)
        except Exception as exc:
            raise ModelTrainingError(f"Failed to save model artifact: {exc}") from exc

    def run_training(self, source: DatasetSource | None = None) -> dict[str, Any]:
        selected_source_text = (source or self.dataset_source).lower()
        if selected_source_text not in {"csv", "mongodb"}:
            raise DatasetLoadError("Unsupported dataset source. Use 'csv' or 'mongodb'.")
        selected_source: DatasetSource = (
            "csv" if selected_source_text == "csv" else "mongodb"
        )

        dataframe = self.load_dataset(selected_source)
        pipeline, metrics = self.train_model(dataframe)
        self.save_model(pipeline, metrics, selected_source)

        return {
            "status": "success",
            "dataset_source": selected_source,
            "rows_used": len(dataframe),
            "model_artifact_path": str(self.model_artifact_path),
            "features": FEATURE_COLUMNS,
            "target": TARGET_COLUMN,
            "metrics": metrics.to_dict(),
        }


def get_training_service() -> TrainingService:
    return TrainingService(
        dataset_csv_path=settings.ml_training_csv_path,
        model_artifact_path=settings.ml_model_artifact_path,
        dataset_source=settings.ml_training_source,
        mongodb_uri=settings.mongodb_uri,
        mongodb_db_name=settings.mongodb_db_name,
        mongodb_collection=settings.ml_training_collection,
        random_state=settings.ml_random_state,
        test_size=settings.ml_test_size,
    )
