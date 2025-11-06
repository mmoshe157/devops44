"""
Snapshot model for rollback capability
"""
from sqlalchemy import Column, String, Text, JSON, ForeignKey, Index, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.models.base import Base, TimestampMixin


class Snapshot(Base, TimestampMixin):
    """
    Snapshot model for storing system state before critical operations
    """
    __tablename__ = "snapshots"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Task relationship
    task_id = Column(UUID(as_uuid=True), ForeignKey("tasks.id"), nullable=False)
    task = relationship("Task", back_populates="snapshots")

    # Snapshot metadata
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # Storage
    s3_path = Column(String(500), nullable=False)  # Path in S3/MinIO
    snapshot_type = Column(String(50), nullable=False)  # terraform_state, k8s_manifest, etc.

    # Affected resources
    affected_resources = Column(JSON, nullable=False)  # List of resources affected
    resource_metadata = Column(JSON, nullable=True)  # Additional metadata about resources

    # Rollback information
    rollback_commands = Column(JSON, nullable=False)  # Commands to execute for rollback
    rollback_order = Column(JSON, nullable=True)  # Ordered list of rollback steps

    # Status
    is_valid = Column(String(50), default=True)  # Can this snapshot be used for rollback?
    rollback_executed_at = Column(DateTime, nullable=True)
    rollback_success = Column(String(50), nullable=True)

    # Indexes
    __table_args__ = (
        Index("idx_snapshot_task_id", "task_id"),
        Index("idx_snapshot_created_at", "created_at"),
        Index("idx_snapshot_type", "snapshot_type"),
    )

    def __repr__(self) -> str:
        return f"<Snapshot(id={self.id}, task_id={self.task_id}, type={self.snapshot_type})>"

    def to_dict(self) -> dict:
        """Convert to dictionary for API responses"""
        return {
            "id": str(self.id),
            "task_id": str(self.task_id),
            "name": self.name,
            "description": self.description,
            "s3_path": self.s3_path,
            "snapshot_type": self.snapshot_type,
            "affected_resources": self.affected_resources,
            "resource_metadata": self.resource_metadata,
            "is_valid": self.is_valid,
            "rollback_executed_at": self.rollback_executed_at.isoformat() if self.rollback_executed_at else None,
            "rollback_success": self.rollback_success,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
