from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from database.mongodb import close_mongo_connection, connect_to_mongo, get_database, init_indexes
from routes import auth, dashboard, prediction, test
from utils.config import settings
from utils.exception_handlers import (
    generic_exception_handler,
    http_exception_handler,
    validation_exception_handler,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    try:
        await connect_to_mongo(settings.mongodb_uri, settings.mongodb_db_name)
        await init_indexes()
        yield
    finally:
        await close_mongo_connection()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "FastAPI backend for an Intelligent Student Performance Prediction System "
        "with JWT authentication, MongoDB storage, ANN-based predictions, and "
        "a service-oriented scikit-learn pipeline."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=settings.cors_origins_list != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

app.include_router(auth.router, prefix=settings.api_prefix)
app.include_router(prediction.router, prefix=settings.api_prefix)
app.include_router(prediction.compat_router, prefix=settings.api_prefix)
app.include_router(prediction.student_performance_router, prefix=settings.api_prefix)
app.include_router(dashboard.router, prefix=settings.api_prefix)
app.include_router(test.router, prefix=settings.api_prefix)


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    return {
        "message": "Intelligent Student Performance Prediction System API",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    try:
        await get_database().command("ping")
        return {"status": "ok", "mongodb": "connected"}
    except Exception:
        return {"status": "degraded", "mongodb": "disconnected"}
