"""
Task management API endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
import uuid

from app.core.database import get_db
from app.models import Task, TaskStatus, TaskType
from app.agents.orchestrator import TaskOrchestrator

router = APIRouter()


# Pydantic schemas
class TaskCreate(BaseModel):
    """Request schema for creating a task"""
    description: str
    type: Optional[str] = "devops"
    context: Optional[dict] = None


class TaskResponse(BaseModel):
    """Response schema for task"""
    id: str
    name: str
    description: str
    type: str
    status: str
    execution_plan: Optional[dict] = None
    results: Optional[dict] = None
    error_message: Optional[str] = None
    created_at: str
    updated_at: str


@router.post("/tasks", response_model=TaskResponse)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new task from natural language description

    The system will:
    1. Parse the natural language request
    2. Search for similar patterns
    3. Create an execution plan
    4. Execute through appropriate agents
    """
    # Create task in database
    task = Task(
        id=uuid.uuid4(),
        name=task_data.description[:100],  # Use first 100 chars as name
        description=task_data.description,
        type=TaskType(task_data.type),
        status=TaskStatus.PENDING,
        user_id=uuid.uuid4(),  # TODO: Get from auth context
    )

    db.add(task)
    await db.commit()
    await db.refresh(task)

    # Execute task through orchestrator (async, non-blocking)
    # In production, this should be queued to Celery or similar
    orchestrator = TaskOrchestrator(db)
    # TODO: Execute in background
    # asyncio.create_task(orchestrator.execute_task(...))

    return TaskResponse(**task.to_dict())


@router.get("/tasks", response_model=List[TaskResponse])
async def list_tasks(
    status: Optional[str] = None,
    type: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db)
):
    """
    List tasks with optional filtering

    Args:
        status: Filter by status (pending, executing, completed, failed)
        type: Filter by type (devops, it, hybrid)
        limit: Maximum number of results
        offset: Offset for pagination
    """
    query = select(Task)

    if status:
        query = query.where(Task.status == TaskStatus(status))
    if type:
        query = query.where(Task.type == TaskType(type))

    query = query.limit(limit).offset(offset).order_by(Task.created_at.desc())

    result = await db.execute(query)
    tasks = result.scalars().all()

    return [TaskResponse(**task.to_dict()) for task in tasks]


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get task details by ID
    """
    result = await db.execute(
        select(Task).where(Task.id == uuid.UUID(task_id))
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return TaskResponse(**task.to_dict())


@router.post("/tasks/{task_id}/cancel")
async def cancel_task(
    task_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Cancel a running task
    """
    result = await db.execute(
        select(Task).where(Task.id == uuid.UUID(task_id))
    )
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if task.status not in [TaskStatus.PENDING, TaskStatus.EXECUTING]:
        raise HTTPException(status_code=400, detail="Task cannot be cancelled")

    # Cancel through orchestrator
    orchestrator = TaskOrchestrator(db)
    cancelled = await orchestrator.cancel_task(task_id)

    if not cancelled:
        raise HTTPException(status_code=500, detail="Failed to cancel task")

    # Update task status
    task.status = TaskStatus.CANCELLED
    await db.commit()

    return {"status": "cancelled", "task_id": task_id}


@router.websocket("/tasks/{task_id}/stream")
async def task_stream(websocket: WebSocket, task_id: str):
    """
    WebSocket endpoint for real-time task updates

    Streams task status, logs, and progress updates to the client
    """
    await websocket.accept()

    try:
        # TODO: Implement real-time streaming from task execution
        # This should subscribe to task updates from RabbitMQ or similar

        await websocket.send_json({
            "type": "connected",
            "task_id": task_id,
            "message": "Connected to task stream"
        })

        # Keep connection alive and send updates
        while True:
            # In production, this would listen to actual task events
            data = await websocket.receive_text()

            # Echo back for now
            await websocket.send_json({
                "type": "echo",
                "data": data
            })

    except WebSocketDisconnect:
        print(f"WebSocket disconnected for task {task_id}")
