"""
Pattern learning service using Qdrant vector database
"""
from typing import Dict, Any, List, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from openai import AsyncOpenAI
import uuid

from app.core.config import settings


class PatternService:
    """
    Service for learning and matching task patterns using vector embeddings
    """

    def __init__(self):
        # Initialize Qdrant client
        self.qdrant = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
            api_key=settings.QDRANT_API_KEY
        )
        self.collection_name = settings.QDRANT_COLLECTION_NAME

        # Initialize OpenAI for embeddings
        self.openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

        # Ensure collection exists
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        """
        Ensure Qdrant collection exists
        """
        try:
            collections = self.qdrant.get_collections().collections
            if not any(c.name == self.collection_name for c in collections):
                self.qdrant.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
                )
        except Exception as e:
            print(f"Error ensuring collection: {e}")

    async def create_embedding(self, text: str) -> List[float]:
        """
        Create embedding vector from text

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        if not self.openai_client:
            # Return dummy embedding if OpenAI not configured
            return [0.0] * 1536

        try:
            response = await self.openai_client.embeddings.create(
                model=settings.PATTERN_EMBEDDING_MODEL,
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error creating embedding: {e}")
            return [0.0] * 1536

    async def store_pattern(
        self,
        pattern_id: str,
        description: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """
        Store a pattern in Qdrant

        Args:
            pattern_id: Unique pattern identifier
            description: Pattern description
            metadata: Pattern metadata

        Returns:
            Success status
        """
        try:
            # Create embedding
            embedding = await self.create_embedding(description)

            # Store in Qdrant
            self.qdrant.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=str(uuid.uuid4()),
                        vector=embedding,
                        payload={
                            "pattern_id": pattern_id,
                            "description": description,
                            **metadata
                        }
                    )
                ]
            )
            return True
        except Exception as e:
            print(f"Error storing pattern: {e}")
            return False

    async def find_similar_patterns(
        self,
        task_description: str,
        threshold: float = 0.85,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find similar patterns using vector similarity search

        Args:
            task_description: Task description to match
            threshold: Similarity threshold (0-1)
            limit: Maximum number of results

        Returns:
            List of similar patterns
        """
        try:
            # Create embedding for query
            query_embedding = await self.create_embedding(task_description)

            # Search Qdrant
            results = self.qdrant.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=limit,
                score_threshold=threshold
            )

            # Format results
            patterns = []
            for result in results:
                patterns.append({
                    "pattern_id": result.payload.get("pattern_id"),
                    "name": result.payload.get("name"),
                    "description": result.payload.get("description"),
                    "template": result.payload.get("template"),
                    "score": result.score,
                    "success_rate": result.payload.get("success_rate", 0.0)
                })

            return patterns

        except Exception as e:
            print(f"Error finding patterns: {e}")
            return []

    async def update_pattern_metrics(
        self,
        pattern_id: str,
        success: bool,
        duration: float
    ) -> bool:
        """
        Update pattern metrics after execution

        Args:
            pattern_id: Pattern identifier
            success: Execution success
            duration: Execution duration

        Returns:
            Success status
        """
        # TODO: Implement pattern metrics update in PostgreSQL
        return True
