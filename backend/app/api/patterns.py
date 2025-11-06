"""
Pattern learning API endpoints
"""
from typing import List
from fastapi import APIRouter
from pydantic import BaseModel

from app.services.pattern_service import PatternService

router = APIRouter()


class PatternSearchRequest(BaseModel):
    """Request schema for pattern search"""
    description: str
    threshold: float = 0.85
    limit: int = 5


@router.post("/patterns/search")
async def search_patterns(request: PatternSearchRequest):
    """
    Find similar patterns using semantic search
    """
    pattern_service = PatternService()
    patterns = await pattern_service.find_similar_patterns(
        task_description=request.description,
        threshold=request.threshold,
        limit=request.limit
    )

    return {
        "patterns": patterns,
        "count": len(patterns)
    }


@router.get("/patterns")
async def list_patterns(
    limit: int = 50,
    offset: int = 0
):
    """
    List learned patterns
    """
    # TODO: Implement pattern listing from database
    return {
        "patterns": [],
        "total": 0
    }
