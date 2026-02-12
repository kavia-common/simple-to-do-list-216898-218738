from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.db import init_db
from src.api.routes import router as tasks_router

openapi_tags = [
    {
        "name": "system",
        "description": "Health checks and general service information.",
    },
    {
        "name": "tasks",
        "description": "CRUD operations for to-do tasks.",
    },
]

app = FastAPI(
    title="To-Do Backend API",
    description="FastAPI backend for a simple To-Do app with SQLite persistence.",
    version="1.0.0",
    openapi_tags=openapi_tags,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, narrow this to your frontend origin.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup() -> None:
    """Initialize database schema on application startup."""
    init_db()


@app.get(
    "/",
    tags=["system"],
    summary="Health check",
    description="Basic liveness endpoint.",
    operation_id="health_check",
)
def health_check():
    """Return a basic health payload."""
    return {"message": "Healthy"}


app.include_router(tasks_router)
