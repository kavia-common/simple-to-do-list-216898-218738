"""Pydantic models for the To-Do API."""
from __future__ import annotations

from datetime import datetime
from pydantic import BaseModel, Field


class Task(BaseModel):
    """A persisted task."""
    id: int = Field(..., description="Unique task identifier.")
    title: str = Field(..., min_length=1, max_length=200, description="Task title.")
    completed: bool = Field(..., description="Whether the task is completed.")
    created_at: datetime = Field(..., description="When the task was created (UTC).")
    updated_at: datetime = Field(..., description="When the task was last updated (UTC).")


class TaskCreate(BaseModel):
    """Payload to create a new task."""
    title: str = Field(..., min_length=1, max_length=200, description="Task title.")


class TaskUpdate(BaseModel):
    """Payload to update a task (partial)."""
    title: str | None = Field(None, min_length=1, max_length=200, description="New task title.")
    completed: bool | None = Field(None, description="Set completion status.")


class TaskList(BaseModel):
    """List wrapper for tasks."""
    items: list[Task] = Field(..., description="Tasks returned by the API.")
