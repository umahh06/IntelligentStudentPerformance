from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FEATURE_COLUMNS = ["attendance", "internal_marks", "study_hours", "previous_scores"]
TARGET_COLUMN = "final_score"

FEATURE_ALIASES: dict[str, tuple[str, ...]] = {
    "attendance": ("attendance", "attendance_percentage"),
    "internal_marks": ("internal_marks", "internal_mark", "assignment_score"),
    "study_hours": ("study_hours", "study_hour", "hours_studied"),
    "previous_scores": ("previous_scores", "previous_score", "previous_marks"),
}

TARGET_ALIASES = ("final_score", "target_score", "performance_score", "score")


def _resolve_column(dataframe: pd.DataFrame, aliases: tuple[str, ...]) -> str | None:
    for alias in aliases:
        if alias in dataframe.columns:
            return alias
    return None


def _coerce_numeric_column(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def prepare_training_dataframe(dataframe: pd.DataFrame) -> pd.DataFrame:
    if dataframe.empty:
        raise ValueError("Training dataset is empty.")

    normalized = pd.DataFrame()

    for canonical_name in FEATURE_COLUMNS:
        source_column = _resolve_column(dataframe, FEATURE_ALIASES[canonical_name])
        if source_column is None:
            raise ValueError(
                f"Dataset is missing feature '{canonical_name}'. "
                f"Supported aliases: {FEATURE_ALIASES[canonical_name]}"
            )
        normalized[canonical_name] = _coerce_numeric_column(dataframe[source_column])

    target_column = _resolve_column(dataframe, TARGET_ALIASES)
    if target_column is None:
        raise ValueError(
            f"Dataset is missing target '{TARGET_COLUMN}'. Supported aliases: {TARGET_ALIASES}"
        )

    normalized[TARGET_COLUMN] = _coerce_numeric_column(dataframe[target_column])
    normalized = normalized.dropna(subset=[TARGET_COLUMN])

    if normalized.empty:
        raise ValueError("Training dataset has no valid target rows after cleaning.")

    return normalized


def prepare_inference_dataframe(payload: dict[str, Any]) -> pd.DataFrame:
    cleaned_payload: dict[str, float] = {}

    for canonical_name in FEATURE_COLUMNS:
        value = None
        for alias in FEATURE_ALIASES[canonical_name]:
            if alias in payload:
                value = payload.get(alias)
                break

        if value is None:
            cleaned_payload[canonical_name] = np.nan
            continue

        try:
            cleaned_payload[canonical_name] = float(value)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Field '{canonical_name}' must be numeric.") from exc

    return pd.DataFrame([cleaned_payload], columns=FEATURE_COLUMNS)


def build_preprocessor() -> ColumnTransformer:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", StandardScaler()),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, FEATURE_COLUMNS),
        ],
        remainder="drop",
    )


def create_model(random_state: int = 42) -> RandomForestRegressor:
    return RandomForestRegressor(
        n_estimators=300,
        max_depth=12,
        min_samples_leaf=2,
        random_state=random_state,
        n_jobs=1,
    )


def build_training_pipeline(random_state: int = 42) -> Pipeline:
    return Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            ("model", create_model(random_state=random_state)),
        ]
    )
