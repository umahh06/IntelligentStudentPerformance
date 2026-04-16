from __future__ import annotations

import argparse
import json
import sys

from services.training_service import DatasetSource, TrainingService, get_training_service


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train and save student performance model.")
    parser.add_argument(
        "--source",
        choices=["csv", "mongodb"],
        default=None,
        help="Training data source. Defaults to ML_TRAINING_SOURCE from environment.",
    )
    parser.add_argument(
        "--dataset-path",
        default=None,
        help="Optional CSV path override for training data.",
    )
    parser.add_argument(
        "--model-path",
        default=None,
        help="Optional model artifact path override.",
    )
    return parser.parse_args()


def build_service_from_args(args: argparse.Namespace) -> TrainingService:
    base_service = get_training_service()

    dataset_csv_path = args.dataset_path or str(base_service.dataset_csv_path)
    model_artifact_path = args.model_path or str(base_service.model_artifact_path)
    source_value = (args.source or base_service.dataset_source).lower()
    if source_value not in {"csv", "mongodb"}:
        raise ValueError("Dataset source must be either 'csv' or 'mongodb'.")
    dataset_source: DatasetSource = "csv" if source_value == "csv" else "mongodb"

    return TrainingService(
        dataset_csv_path=dataset_csv_path,
        model_artifact_path=model_artifact_path,
        dataset_source=dataset_source,
        mongodb_uri=base_service.mongodb_uri,
        mongodb_db_name=base_service.mongodb_db_name,
        mongodb_collection=base_service.mongodb_collection,
        random_state=base_service.random_state,
        test_size=base_service.test_size,
    )


def main() -> int:
    args = parse_args()
    service = build_service_from_args(args)

    source: DatasetSource | None = None
    if args.source in {"csv", "mongodb"}:
        source = args.source

    result = service.run_training(source=source)
    print("Training completed successfully.")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Training failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
