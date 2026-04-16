import os
import random
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from utils.preprocessing import FEATURE_COLUMNS, TARGET_COLUMN, build_preprocessor

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"

BASE_DIR = Path(__file__).resolve().parents[1]
DATASET_PATH = BASE_DIR / "sample_data" / "student_performance_sample.csv"
ARTIFACT_DIR = BASE_DIR / "models" / "artifacts"
MODEL_PATH = ARTIFACT_DIR / "student_performance_ann.h5"
PREPROCESSOR_PATH = ARTIFACT_DIR / "preprocessor.joblib"


def set_seed(seed: int = 42) -> None:
    random.seed(seed)
    np.random.seed(seed)
    tf.random.set_seed(seed)


def build_ann(input_dim: int) -> tf.keras.Model:
    model = tf.keras.Sequential(
        [
            tf.keras.layers.Input(shape=(input_dim,)),
            tf.keras.layers.Dense(64, activation="relu"),
            tf.keras.layers.Dense(32, activation="relu"),
            tf.keras.layers.Dense(1, activation="linear"),
        ]
    )
    model.compile(optimizer="adam", loss="mse", metrics=["mae"])
    return model


def main() -> None:
    if not DATASET_PATH.exists():
        raise FileNotFoundError(f"Dataset not found at: {DATASET_PATH}")

    df = pd.read_csv(DATASET_PATH)
    required_columns = set(FEATURE_COLUMNS + [TARGET_COLUMN])
    missing_columns = required_columns - set(df.columns)
    if missing_columns:
        raise ValueError(f"Dataset missing required columns: {sorted(missing_columns)}")

    set_seed()

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN].astype(float)

    preprocessor = build_preprocessor()
    X_transformed = preprocessor.fit_transform(X)
    if hasattr(X_transformed, "toarray"):
        X_transformed = X_transformed.toarray()
    X_transformed = np.asarray(X_transformed, dtype=np.float32)

    X_train, X_val, y_train, y_val = train_test_split(
        X_transformed, y, test_size=0.2, random_state=42
    )

    model = build_ann(input_dim=X_train.shape[1])
    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor="val_loss", patience=25, restore_best_weights=True
    )

    model.fit(
        X_train,
        y_train,
        validation_data=(X_val, y_val),
        epochs=250,
        batch_size=8,
        callbacks=[early_stopping],
        verbose=0,
    )

    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    model.save(MODEL_PATH)
    joblib.dump(preprocessor, PREPROCESSOR_PATH)

    val_loss, val_mae = model.evaluate(X_val, y_val, verbose=0)
    print("Training completed successfully.")
    print(f"Model saved to: {MODEL_PATH}")
    print(f"Preprocessor saved to: {PREPROCESSOR_PATH}")
    print(f"Validation loss (MSE): {val_loss:.4f}")
    print(f"Validation MAE: {val_mae:.4f}")


if __name__ == "__main__":
    main()
