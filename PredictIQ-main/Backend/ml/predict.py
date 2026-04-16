from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from services.prediction_service import PredictionService, get_prediction_service


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run student performance prediction.")
    parser.add_argument(
        "--input-json",
        default=None,
        help='JSON payload. Example: \'{"attendance": 85, "internal_marks": 78, "study_hours": 3.5, "previous_scores": 80}\'',
    )
    parser.add_argument("--attendance", type=float, default=None)
    parser.add_argument("--internal-marks", type=float, default=None)
    parser.add_argument("--study-hours", type=float, default=None)
    parser.add_argument("--previous-scores", type=float, default=None)
    parser.add_argument(
        "--model-path",
        default=None,
        help="Optional model artifact path override.",
    )
    parser.add_argument(
        "--pass-threshold",
        type=float,
        default=None,
        help="Optional pass/fail threshold override.",
    )
    return parser.parse_args()


def build_payload(args: argparse.Namespace) -> dict[str, Any]:
    if args.input_json:
        payload = json.loads(args.input_json)
        if not isinstance(payload, dict):
            raise ValueError("`--input-json` must represent a JSON object.")
        return payload

    required_values = {
        "attendance": args.attendance,
        "internal_marks": args.internal_marks,
        "study_hours": args.study_hours,
        "previous_scores": args.previous_scores,
    }
    missing = [key for key, value in required_values.items() if value is None]
    if missing:
        raise ValueError(
            "Missing input values. Provide `--input-json` or pass all numeric flags: "
            "--attendance, --internal-marks, --study-hours, --previous-scores."
        )

    return required_values


def build_service_from_args(args: argparse.Namespace) -> PredictionService:
    base_service = get_prediction_service()
    model_artifact_path = args.model_path or str(base_service.model_artifact_path)
    pass_threshold = (
        float(args.pass_threshold) if args.pass_threshold is not None else base_service.pass_threshold
    )
    return PredictionService(model_artifact_path=model_artifact_path, pass_threshold=pass_threshold)


def main() -> int:
    args = parse_args()
    payload = build_payload(args)
    service = build_service_from_args(args)

    result = service.predict(payload)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"Prediction failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
