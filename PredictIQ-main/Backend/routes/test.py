from datetime import datetime, timezone

from fastapi import APIRouter

from schemas.student import StudentInput

router = APIRouter(prefix="/test", tags=["Test"])


@router.get("/ping")
async def ping() -> dict[str, str]:
    return {
        "message": "Backend is running.",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.post("/echo-student")
async def echo_student_payload(payload: StudentInput) -> dict[str, object]:
    return {
        "message": "Payload accepted. Use this endpoint to test request format from Swagger.",
        "received_payload": payload.model_dump(),
    }
