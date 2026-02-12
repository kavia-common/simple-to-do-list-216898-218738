"""API routes for task CRUD."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse

from src.api.db import get_conn
from src.api.models import Task, TaskCreate, TaskList, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


def _row_to_task(row: Any) -> Task:
    """Convert sqlite row to Task."""
    return Task(
        id=int(row["id"]),
        title=str(row["title"]),
        completed=bool(row["completed"]),
        created_at=datetime.fromisoformat(row["created_at"].replace(" ", "T")),
        updated_at=datetime.fromisoformat(row["updated_at"].replace(" ", "T")),
    )


@router.get(
    "",
    response_model=TaskList,
    summary="List tasks",
    description="Return tasks ordered by most recently updated first.",
    operation_id="list_tasks",
)
def list_tasks(
    completed: bool | None = Query(None, description="If provided, filter by completion status."),
) -> TaskList:
    """List tasks, optionally filtered by completion status."""
    with get_conn() as conn:
        if completed is None:
            rows = conn.execute(
                "SELECT * FROM tasks ORDER BY datetime(updated_at) DESC, id DESC"
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM tasks WHERE completed=? ORDER BY datetime(updated_at) DESC, id DESC",
                (1 if completed else 0,),
            ).fetchall()
    return TaskList(items=[_row_to_task(r) for r in rows])


@router.post(
    "",
    response_model=Task,
    status_code=201,
    summary="Create a task",
    description="Create a new task with `completed=false`.",
    operation_id="create_task",
)
def create_task(payload: TaskCreate) -> Task:
    """Create a new task."""
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (title, completed) VALUES (?, 0) RETURNING *",
            (payload.title.strip(),),
        )
        row = cur.fetchone()
    return _row_to_task(row)


@router.patch(
    "/{task_id}",
    response_model=Task,
    summary="Update a task",
    description="Update task title and/or completion status.",
    operation_id="update_task",
)
def update_task(task_id: int, payload: TaskUpdate) -> Task:
    """Update a task by id."""
    if payload.title is None and payload.completed is None:
        raise HTTPException(status_code=400, detail="No fields provided to update.")

    fields = []
    values: list[Any] = []

    if payload.title is not None:
        fields.append("title=?")
        values.append(payload.title.strip())
    if payload.completed is not None:
        fields.append("completed=?")
        values.append(1 if payload.completed else 0)

    values.append(task_id)

    with get_conn() as conn:
        existing = conn.execute("SELECT id FROM tasks WHERE id=?", (task_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Task not found.")

        conn.execute(f"UPDATE tasks SET {', '.join(fields)} WHERE id=?", tuple(values))
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()

    return _row_to_task(row)


@router.delete(
    "/{task_id}",
    status_code=204,
    summary="Delete a task",
    description="Delete a task by id.",
    operation_id="delete_task",
)
def delete_task(task_id: int) -> JSONResponse:
    """Delete a task by id."""
    with get_conn() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Task not found.")
    return JSONResponse(status_code=204, content=None)
