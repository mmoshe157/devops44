from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional, Any
from datetime import datetime
from ..core.database import get_db

router = APIRouter(prefix="/workflows", tags=["workflows"])

class WorkflowNode(BaseModel):
    id: str
    type: str
    data: dict
    position: dict

class WorkflowEdge(BaseModel):
    id: str
    source: str
    target: str
    type: Optional[str] = None
    label: Optional[str] = None

class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    nodes: List[WorkflowNode]
    edges: List[WorkflowEdge]

class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    nodes: Optional[List[WorkflowNode]] = None
    edges: Optional[List[WorkflowEdge]] = None

class Workflow(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    status: str
    nodes: List[WorkflowNode]
    edges: List[WorkflowEdge]
    created_at: str
    updated_at: Optional[str] = None
    last_run: Optional[str] = None

# In-memory workflow storage (in production, this would be in database)
workflows_db: List[dict] = [
    {
        "id": "wf_sample_1",
        "name": "Sample Deployment Workflow",
        "description": "Example workflow for deploying applications",
        "status": "active",
        "nodes": [
            {
                "id": "start",
                "type": "start",
                "data": {"label": "Start"},
                "position": {"x": 100, "y": 100}
            },
            {
                "id": "task1",
                "type": "task",
                "data": {"label": "Build Docker Image", "description": "Build application container"},
                "position": {"x": 100, "y": 200}
            },
            {
                "id": "task2",
                "type": "task",
                "data": {"label": "Deploy to Staging", "description": "Deploy to staging environment"},
                "position": {"x": 100, "y": 300}
            },
            {
                "id": "end",
                "type": "end",
                "data": {"label": "End"},
                "position": {"x": 100, "y": 400}
            }
        ],
        "edges": [
            {"id": "e1", "source": "start", "target": "task1", "type": "success"},
            {"id": "e2", "source": "task1", "target": "task2", "type": "success"},
            {"id": "e3", "source": "task2", "target": "end", "type": "success"}
        ],
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": None,
        "last_run": None
    }
]

@router.get("", response_model=List[Workflow])
async def get_workflows():
    """Get all workflows"""
    return [Workflow(**wf) for wf in workflows_db]

@router.get("/{workflow_id}", response_model=Workflow)
async def get_workflow(workflow_id: str):
    """Get a specific workflow"""
    workflow = next((wf for wf in workflows_db if wf["id"] == workflow_id), None)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return Workflow(**workflow)

@router.post("", response_model=Workflow)
async def create_workflow(workflow: WorkflowCreate):
    """Create a new workflow"""
    new_workflow = {
        "id": f"wf_{len(workflows_db) + 1}",
        "name": workflow.name,
        "description": workflow.description,
        "status": "draft",
        "nodes": [node.dict() for node in workflow.nodes],
        "edges": [edge.dict() for edge in workflow.edges],
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": None,
        "last_run": None
    }
    workflows_db.append(new_workflow)
    return Workflow(**new_workflow)

@router.put("/{workflow_id}", response_model=Workflow)
async def update_workflow(workflow_id: str, update: WorkflowUpdate):
    """Update a workflow"""
    workflow = next((wf for wf in workflows_db if wf["id"] == workflow_id), None)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    if update.name is not None:
        workflow["name"] = update.name
    if update.description is not None:
        workflow["description"] = update.description
    if update.status is not None:
        workflow["status"] = update.status
    if update.nodes is not None:
        workflow["nodes"] = [node.dict() for node in update.nodes]
    if update.edges is not None:
        workflow["edges"] = [edge.dict() for edge in update.edges]

    workflow["updated_at"] = datetime.utcnow().isoformat()

    return Workflow(**workflow)

@router.delete("/{workflow_id}")
async def delete_workflow(workflow_id: str):
    """Delete a workflow"""
    global workflows_db
    workflow = next((wf for wf in workflows_db if wf["id"] == workflow_id), None)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    workflows_db = [wf for wf in workflows_db if wf["id"] != workflow_id]
    return {"message": "Workflow deleted successfully"}

@router.post("/{workflow_id}/execute")
async def execute_workflow(workflow_id: str, params: Optional[dict] = None):
    """Execute a workflow"""
    workflow = next((wf for wf in workflows_db if wf["id"] == workflow_id), None)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")

    workflow["last_run"] = datetime.utcnow().isoformat()

    return {
        "message": "Workflow execution started",
        "workflow_id": workflow_id,
        "execution_id": f"exec_{datetime.utcnow().timestamp()}"
    }
