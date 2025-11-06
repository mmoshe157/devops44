"""
Pattern model for learned task patterns
"""
from sqlalchemy import Column, String, Text, Integer, Float, JSON, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.models.base import Base, TimestampMixin


class Pattern(Base, TimestampMixin):
    """
    Pattern model for storing learned task patterns
    Embeddings are stored in Qdrant, this model stores metadata
    """
    __tablename__ = "patterns"

    # Primary key
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Pattern identification
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    task_type = Column(String(50), nullable=False)  # devops, it, hybrid

    # Vector embedding (stored in Qdrant, this is just the reference ID)
    qdrant_point_id = Column(String(100), nullable=False, unique=True)

    # Pattern details
    template = Column(JSON, nullable=False)  # Template execution plan
    parameters = Column(JSON, nullable=False)  # Required and optional parameters
    example_tasks = Column(JSON, nullable=True)  # List of example task descriptions

    # Performance metrics
    success_rate = Column(Float, default=0.0)  # Success rate (0.0 to 1.0)
    usage_count = Column(Integer, default=0)  # Times this pattern was used
    average_duration = Column(Float, nullable=True)  # Average execution time in seconds
    last_used_at = Column(String(100), nullable=True)

    # Learning metadata
    confidence_score = Column(Float, default=0.0)  # How confident we are in this pattern
    source = Column(String(50), default="learned")  # learned, manual, imported

    # Similar patterns (for recommendations)
    similar_pattern_ids = Column(JSON, nullable=True)  # List of similar pattern IDs

    # Relationships
    tasks = relationship("Task", back_populates="pattern")

    # Indexes
    __table_args__ = (
        Index("idx_pattern_task_type", "task_type"),
        Index("idx_pattern_success_rate", "success_rate"),
        Index("idx_pattern_usage_count", "usage_count"),
        Index("idx_pattern_qdrant_id", "qdrant_point_id"),
    )

    def __repr__(self) -> str:
        return f"<Pattern(id={self.id}, name={self.name}, success_rate={self.success_rate})>"

    def to_dict(self) -> dict:
        """Convert to dictionary for API responses"""
        return {
            "id": str(self.id),
            "name": self.name,
            "description": self.description,
            "task_type": self.task_type,
            "template": self.template,
            "parameters": self.parameters,
            "example_tasks": self.example_tasks,
            "success_rate": self.success_rate,
            "usage_count": self.usage_count,
            "average_duration": self.average_duration,
            "confidence_score": self.confidence_score,
            "source": self.source,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
