"""
Audit log model for compliance and tracking
"""
from sqlalchemy import Column, String, Text, JSON, ForeignKey, Index, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.models.base import Base, TimestampMixin


class AuditLog(Base, TimestampMixin):
    """
    Immutable audit log for all system actions
    """
    __tablename__ = "audit_logs"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # User and action
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    user = relationship("User", back_populates="audit_logs")
    action = Column(String(100), nullable=False)  # create_task, execute_command, rollback, etc.

    # Task relationship (if applicable)
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=True)
    task = relationship("Task", back_populates="audit_logs")

    # Resource details
    resource_type = Column(String(100), nullable=False)  # task, user, server, etc.
    resource_id = Column(String(255), nullable=True)
    resource_name = Column(String(255), nullable=True)

    # State changes
    before_state = Column(JSON, nullable=True)  # State before action
    after_state = Column(JSON, nullable=True)  # State after action
    changes = Column(JSON, nullable=True)  # Specific changes made

    # Execution details
    result = Column(String(50), nullable=False)  # success, failure, partial
    error_message = Column(Text, nullable=True)
    duration_ms = Column(Integer, nullable=True)

    # Network and security
    ip_address = Column(String(45), nullable=True)  # IPv4 or IPv6
    user_agent = Column(String(500), nullable=True)
    session_id = Column(String(255), nullable=True)

    # Additional metadata
    extra_data = Column(JSON, nullable=True)  # Any additional context (renamed from metadata to avoid SQLAlchemy conflict)
    tags = Column(JSON, nullable=True)  # Tags for categorization

    # Indexes for fast querying
    __table_args__ = (
        Index("idx_audit_user_id", "user_id"),
        Index("idx_audit_task_id", "task_id"),
        Index("idx_audit_action", "action"),
        Index("idx_audit_resource_type", "resource_type"),
        Index("idx_audit_result", "result"),
        Index("idx_audit_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, action={self.action}, result={self.result})>"

    def to_dict(self) -> dict:
        """Convert to dictionary for API responses"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "action": self.action,
            "task_id": str(self.task_id) if self.task_id else None,
            "resource_type": self.resource_type,
            "resource_id": self.resource_id,
            "resource_name": self.resource_name,
            "result": self.result,
            "error_message": self.error_message,
            "duration_ms": self.duration_ms,
            "ip_address": self.ip_address,
            "extra_data": self.extra_data,
            "tags": self.tags,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
