"""
Snapshot service for rollback capability using MinIO/S3
"""
from typing import Dict, Any, List
import json
from datetime import datetime
import boto3
from botocore.exceptions import ClientError

from app.core.config import settings


class SnapshotService:
    """
    Service for creating and managing snapshots for rollback
    """

    def __init__(self):
        # Initialize S3/MinIO client
        self.s3_client = boto3.client(
            's3',
            endpoint_url=settings.S3_ENDPOINT_URL,
            aws_access_key_id=settings.S3_ACCESS_KEY,
            aws_secret_access_key=settings.S3_SECRET_KEY,
            region_name=settings.S3_REGION
        )
        self.bucket_name = settings.S3_BUCKET_NAME

    async def create_snapshot(
        self,
        task_id: str,
        step_id: str,
        snapshot_type: str,
        resources: List[Any],
        rollback_commands: str
    ) -> Dict[str, Any]:
        """
        Create a snapshot before executing a critical operation

        Args:
            task_id: Task identifier
            step_id: Step identifier
            snapshot_type: Type of snapshot (terraform, k8s, docker, etc.)
            resources: List of affected resources
            rollback_commands: Commands to execute for rollback

        Returns:
            Snapshot metadata
        """
        snapshot_id = f"{task_id}_{step_id}_{datetime.utcnow().isoformat()}"
        s3_key = f"snapshots/{task_id}/{snapshot_id}.json"

        # Prepare snapshot data
        snapshot_data = {
            "snapshot_id": snapshot_id,
            "task_id": task_id,
            "step_id": step_id,
            "snapshot_type": snapshot_type,
            "timestamp": datetime.utcnow().isoformat(),
            "resources": resources,
            "rollback_commands": rollback_commands
        }

        try:
            # Upload to S3/MinIO
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=json.dumps(snapshot_data),
                ContentType='application/json'
            )

            return {
                "id": snapshot_id,
                "s3_path": s3_key,
                "snapshot_type": snapshot_type,
                "status": "created"
            }

        except ClientError as e:
            print(f"Error creating snapshot: {e}")
            return {
                "id": snapshot_id,
                "error": str(e),
                "status": "failed"
            }

    async def get_snapshot(
        self,
        snapshot_id: str,
        task_id: str
    ) -> Dict[str, Any]:
        """
        Retrieve a snapshot from storage

        Args:
            snapshot_id: Snapshot identifier
            task_id: Task identifier

        Returns:
            Snapshot data
        """
        s3_key = self._build_s3_key(snapshot_id, task_id)

        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )

            snapshot_data = json.loads(response['Body'].read())
            return snapshot_data

        except ClientError as e:
            print(f"Error retrieving snapshot: {e}")
            return {"error": str(e)}

    async def execute_rollback(
        self,
        snapshot_id: str,
        task_id: str
    ) -> Dict[str, Any]:
        """
        Execute rollback using snapshot

        Args:
            snapshot_id: Snapshot identifier
            task_id: Task identifier

        Returns:
            Rollback result
        """
        # Get snapshot
        snapshot = await self.get_snapshot(snapshot_id, task_id)

        if "error" in snapshot:
            return {"error": f"Failed to retrieve snapshot: {snapshot['error']}"}

        # Execute rollback commands
        # TODO: Implement actual rollback execution based on snapshot type
        rollback_commands = snapshot.get("rollback_commands", "")

        return {
            "status": "rolled_back",
            "snapshot_id": snapshot_id,
            "commands_executed": rollback_commands
        }

    async def list_snapshots(
        self,
        task_id: str
    ) -> List[Dict[str, Any]]:
        """
        List all snapshots for a task

        Args:
            task_id: Task identifier

        Returns:
            List of snapshots
        """
        prefix = f"snapshots/{task_id}/"

        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )

            snapshots = []
            for obj in response.get('Contents', []):
                snapshots.append({
                    "key": obj['Key'],
                    "size": obj['Size'],
                    "last_modified": obj['LastModified'].isoformat()
                })

            return snapshots

        except ClientError as e:
            print(f"Error listing snapshots: {e}")
            return []

    def _build_s3_key(self, snapshot_id: str, task_id: str) -> str:
        """Build S3 key from snapshot ID and task ID"""
        return f"snapshots/{task_id}/{snapshot_id}.json"
