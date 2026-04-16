from typing import Any

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERICAL_FEATURES = ["attendance", "study_hours", "previous_marks", "assignment_score"]
CATEGORICAL_FEATURES = ["behavior"]
FEATURE_COLUMNS = NUMERICAL_FEATURES + CATEGORICAL_FEATURES
TARGET_COLUMN = "final_score"


def build_preprocessor() -> ColumnTransformer:
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="mean")),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore")),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipeline, NUMERICAL_FEATURES),
            ("cat", categorical_pipeline, CATEGORICAL_FEATURES),
        ]
    )


def prepare_input_dataframe(payload: dict[str, Any]) -> pd.DataFrame:
    clean_record: dict[str, Any] = {}
    for column in NUMERICAL_FEATURES:
        value = payload.get(column)
        clean_record[column] = np.nan if value is None else float(value)

    behavior_value = payload.get("behavior")
    clean_record["behavior"] = (
        np.nan if behavior_value is None or behavior_value == "" else str(behavior_value).lower()
    )
    return pd.DataFrame([clean_record], columns=FEATURE_COLUMNS)


def preprocess_dataframe(df: pd.DataFrame, preprocessor: ColumnTransformer) -> np.ndarray:
    transformed = preprocessor.transform(df)
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    return np.asarray(transformed, dtype=np.float32)
