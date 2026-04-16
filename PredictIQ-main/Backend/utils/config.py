from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    app_name: str = "Intelligent Student Performance Prediction System API"
    app_version: str = "1.0.0"
    api_prefix: str = "/api"

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "student_prediction_db"

    jwt_secret_key: str = "change-this-secret-key"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    cors_origins: str = Field(default="*")

    model_path: str = str(BASE_DIR / "models" / "artifacts" / "student_performance_ann.h5")
    preprocessor_path: str = str(BASE_DIR / "models" / "artifacts" / "preprocessor.joblib")

    ml_model_artifact_path: str = str(
        BASE_DIR / "models" / "artifacts" / "student_performance_model.pkl"
    )
    ml_training_source: str = "csv"
    ml_training_csv_path: str = str(BASE_DIR / "sample_data" / "student_performance_sample.csv")
    ml_training_collection: str = "student_training_data"
    ml_random_state: int = 42
    ml_test_size: float = 0.2
    prediction_pass_threshold: float = 40.0

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    @property
    def cors_origins_list(self) -> list[str]:
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
