"""
Snapshot and rollback API endpoints
"""
from typing import List
from fastapi import APIRouter, HTTPException

from app.services.snapshot_service import SnapshotService

router = APIRouter()


@router.get("/snapshots")
async def list_snapshots(task_id: str):
    """
    List all snapshots for a task
    """
    snapshot_service = SnapshotService()
    snapshots = await snapshot_service.list_snapshots(task_id)

    return {
        "task_id": task_id,
        "snapshots": snapshots,
        "count": len(snapshots)
    }


@router.post("/snapshots/{snapshot_id}/rollback")
async def execute_rollback(snapshot_id: str, task_id: str):
    """
    Execute rollback using a snapshot
    """
    snapshot_service = SnapshotService()
    result = await snapshot_service.execute_rollback(snapshot_id, task_id)

    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])

    return result
