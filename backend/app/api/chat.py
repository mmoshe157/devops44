from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import uuid
from ..core.config import settings
from ..core.database import get_db
from ..models.task import Task as TaskModel, TaskType, TaskStatus
from ..models.user import User
from ..agents.orchestrator import TaskOrchestrator

router = APIRouter(prefix="/chat", tags=["chat"])

class ChatMessageRequest(BaseModel):
    message: str
    context: Optional[dict] = None

class ChatMessage(BaseModel):
    id: str
    role: str
    content: str
    timestamp: str
    status: Optional[str] = None
    task_id: Optional[str] = None

# In-memory chat history (in production, this would be stored in database)
chat_history: List[dict] = []

async def execute_task_with_orchestrator(
    task_id: str,
    description: str,
    task_type: str,
    user_id: str,
    db: AsyncSession
):
    """Background task to execute via orchestrator"""
    try:
        # Initialize orchestrator with database session
        orchestrator = TaskOrchestrator(db)

        # Execute through LangGraph workflow
        final_state = await orchestrator.execute_task(
            task_id=task_id,
            task_description=description,
            task_type=task_type,
            user_id=user_id
        )

        # Update task in database with final state
        result = await db.execute(select(TaskModel).where(TaskModel.id == uuid.UUID(task_id)))
        task = result.scalar_one_or_none()

        if task:
            task.status = TaskStatus[final_state["status"].upper()] if final_state["status"].upper() in TaskStatus.__members__ else TaskStatus.COMPLETED
            task.execution_plan = final_state.get("execution_plan")
            task.agent_assignments = final_state.get("agent_assignments")
            task.results = final_state.get("results")

            # Convert messages list to text
            messages = final_state.get("messages", [])
            task.logs = "\n".join(messages) if messages else None

            if final_state.get("errors"):
                task.error_message = "; ".join(final_state["errors"])
                task.status = TaskStatus.FAILED

            await db.commit()

    except Exception as e:
        print(f"Error executing task {task_id}: {str(e)}")
        # Update task status to failed
        try:
            result = await db.execute(select(TaskModel).where(TaskModel.id == uuid.UUID(task_id)))
            task = result.scalar_one_or_none()
            if task:
                task.status = TaskStatus.FAILED
                task.error_message = str(e)
                await db.commit()
        except:
            pass

def parse_task_request(message: str) -> Optional[dict]:
    """Parse user message to detect task creation intent"""
    message_lower = message.lower()

    # Action keywords that indicate task creation
    action_keywords = {
        "deploy": "devops",
        "setup": "devops",
        "configure": "devops",
        "install": "devops",
        "build": "devops",
        "create environment": "devops",
        "provision": "devops",
        "scale": "devops",
        "update": "it",
        "restart": "it",
        "backup": "it",
        "monitor": "it",
        "check": "it",
        "fix": "it",
    }

    for keyword, task_type in action_keywords.items():
        if keyword in message_lower:
            return {
                "description": message,
                "task_type": task_type
            }

    return None

@router.post("", response_model=ChatMessage)
async def send_message(
    request: ChatMessageRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """Send a message to the AI assistant - creates and executes tasks via orchestrator"""
    try:
        # Parse message to detect task creation intent
        task_info = parse_task_request(request.message)

        task_id = None
        response_content = ""

        if task_info:
            # Get or create default user
            result = await db.execute(select(User).limit(1))
            user = result.scalar_one_or_none()

            if not user:
                # Create default user
                user = User(
                    id=uuid.uuid4(),
                    username="system",
                    email="system@agentic-ops.local",
                    hashed_password="",
                    full_name="System User",
                    is_active=True
                )
                db.add(user)
                await db.flush()

            # Determine task type
            task_type_enum = TaskType.DEVOPS if task_info["task_type"] == "devops" else TaskType.IT

            # Create task in database (let database defaults handle has_snapshot and rollback_executed)
            task = TaskModel(
                id=uuid.uuid4(),
                name=task_info["description"][:100],
                description=task_info["description"],
                type=task_type_enum,
                status=TaskStatus.PENDING,
                user_id=user.id,
                subtask_count=0,
                completed_subtask_count=0
                # has_snapshot and rollback_executed will use database server_default='false'
            )

            db.add(task)
            await db.commit()
            await db.refresh(task)

            task_id = str(task.id)

            # Queue task for orchestrator execution in background
            background_tasks.add_task(
                execute_task_with_orchestrator,
                task_id=task_id,
                description=task_info["description"],
                task_type=task_info["task_type"],
                user_id=str(user.id),
                db=db
            )

            # Format response with task details
            status_emoji = {
                "pending": "⏳",
                "planning": "📝",
                "executing": "⚙️",
                "validating": "✔️",
                "completed": "✅",
                "failed": "❌"
            }.get(task.status.value.lower(), "❓")

            response_content = f"""{status_emoji} **Task Created and Queued**

**Task ID**: `{task_id[:8]}...`
**Type**: {task.type.value.upper()}
**Description**: {task.description}

The multi-agent orchestrator is processing your request:
→ Planner → {task.type.value.upper()} Executor → Validator

Use Task ID `{task_id[:8]}...` to monitor progress in the Tasks page."""

        else:
            # Handle non-task messages (queries, status checks, etc.)
            if any(word in request.message.lower() for word in ["status", "tasks", "list", "show"]):
                # List recent tasks
                result = await db.execute(
                    select(TaskModel).order_by(desc(TaskModel.created_at)).limit(5)
                )
                tasks = result.scalars().all()

                if tasks:
                    response_content = "📊 **Recent Tasks:**\n\n"
                    for task in tasks:
                        status_emoji = {
                            "pending": "⏳",
                            "planning": "📝",
                            "executing": "⚙️",
                            "validating": "✔️",
                            "completed": "✅",
                            "failed": "❌"
                        }.get(task.status.value.lower(), "❓")

                        response_content += f"{status_emoji} **{task.name}**\n"
                        response_content += f"   Status: {task.status.value} | Type: {task.type.value.upper()}\n"
                        response_content += f"   ID: `{str(task.id)[:8]}...`\n"

                        # Show execution progress for active tasks
                        if task.execution_plan and task.total_steps:
                            response_content += f"   Progress: {task.completed_subtask_count}/{task.total_steps} steps\n"

                        # Show results or errors
                        if task.status.value == "COMPLETED" and task.results:
                            response_content += f"   ✓ Execution completed successfully\n"
                        elif task.status.value == "FAILED" and task.error_message:
                            error_preview = task.error_message[:60] + "..." if len(task.error_message) > 60 else task.error_message
                            response_content += f"   ✗ Error: {error_preview}\n"

                        response_content += "\n"
                else:
                    response_content = "No tasks found yet. Try creating one by asking me to deploy, setup, or configure something!"
            else:
                # Generic response for other messages
                response_content = """I'm your AI DevOps/IT orchestration assistant powered by multi-agent LLM system.

I can help you:
- **Deploy** applications and services
- **Setup** new environments and infrastructure
- **Configure** systems and services
- **Monitor** and check system status
- **Backup** and restore data
- **Scale** infrastructure

Just tell me what you need, and I'll create a task that will be executed by specialized agents (Planner, DevOps, IT, Validation, Debug) working together through a LangGraph workflow.

Type 'status' or 'list tasks' to see recent executions."""

        # Store messages in history
        user_msg = {
            "id": f"msg_{len(chat_history)}",
            "role": "user",
            "content": request.message,
            "timestamp": datetime.utcnow().isoformat()
        }
        chat_history.append(user_msg)

        assistant_msg = {
            "id": f"msg_{len(chat_history)}",
            "role": "assistant",
            "content": response_content,
            "timestamp": datetime.utcnow().isoformat(),
            "task_id": task_id
        }
        chat_history.append(assistant_msg)

        return ChatMessage(**assistant_msg)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process message: {str(e)}")

@router.get("/history", response_model=List[ChatMessage])
async def get_history():
    """Get chat history"""
    return [ChatMessage(**msg) for msg in chat_history]

@router.delete("/history")
async def clear_history():
    """Clear chat history"""
    global chat_history
    chat_history = []
    return {"message": "Chat history cleared"}
