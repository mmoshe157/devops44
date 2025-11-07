"""
Task model for tracking execution tasks
"""
import enum
from typing import Optional
from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    Float,
    Enum,
    JSON,
    Boolean,
    ForeignKey,
    Index
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.models.base import Base, TimestampMixin


class TaskType(str, enum.Enum):
    """Type of task"""
    DEVOPS = "devops"
    IT = "it"
    HYBRID = "hybrid"


class TaskStatus(str, enum.Enum):
    """Task execution status"""
    PENDING = "pending"
    PLANNING = "planning"
    EXECUTING = "executing"
    VALIDATING = "validating"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    ROLLING_BACK = "rolling_back"


class Task(Base, TimestampMixin):
    """
    Task model representing a single automation task
    """
    __tablename__ = "tasks"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Basic info
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    type = Column(Enum(TaskType), nullable=False, default=TaskType.DEVOPS)
    status = Column(Enum(TaskStatus), nullable=False, default=TaskStatus.PENDING)

    # User info
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="tasks")

    # Execution details
    execution_plan = Column(JSON, nullable=True)  # List of subtasks with dependencies
    agent_assignments = Column(JSON, nullable=True)  # Which agents handle which subtasks
    results = Column(JSON, nullable=True)  # Execution results
    logs = Column(Text, nullable=True)  # Execution logs
    error_message = Column(Text, nullable=True)  # Error details if failed

    # Metrics
    duration_seconds = Column(Float, nullable=True)  # Total execution time
    subtask_count = Column(Integer, server_default='0')
    completed_subtask_count = Column(Integer, server_default='0')

    # Pattern learning
    pattern_id = Column(UUID(as_uuid=True), ForeignKey("patterns.id"), nullable=True)
    pattern = relationship("Pattern", back_populates="tasks")
    similarity_score = Column(Float, nullable=True)  # Similarity to matched pattern

    # Rollback info
    has_snapshot = Column(Boolean, default=False)
    rollback_executed = Column(Boolean, default=False)
    rollback_task_id = Column(UUID(as_uuid=True), nullable=True)  # If this is a rollback task

    # Relationships
    snapshots = relationship("Snapshot", back_populates="task", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="task", cascade="all, delete-orphan")

    # Indexes
    __table_args__ = (
        Index("idx_task_status", "status"),
        Index("idx_task_type", "type"),
        Index("idx_task_user_id", "user_id"),
        Index("idx_task_created_at", "created_at"),
        Index("idx_task_pattern_id", "pattern_id"),
    )

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, name={self.name}, status={self.status})>"

    def to_dict(self) -> dict:
        """Convert to dictionary for API responses"""
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "type": self.type.value,
            "status": self.status.value,
            "user_id": str(self.user_id),
            "execution_plan": self.execution_plan,
            "agent_assignments": self.agent_assignments,
            "results": self.results,
            "error_message": self.error_message,
            "duration_seconds": self.duration_seconds,
            "subtask_count": self.subtask_count,
            "completed_subtask_count": self.completed_subtask_count,
            "pattern_id": str(self.pattern_id) if self.pattern_id else None,
            "similarity_score": self.similarity_score,
            "has_snapshot": self.has_snapshot,
            "rollback_executed": self.rollback_executed,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
