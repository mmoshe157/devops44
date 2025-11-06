"""
Debug Agent - Handles errors and manages rollbacks
"""
from typing import Dict, Any
from app.agents.base import BaseAgent, AgentState
from app.services.snapshot_service import SnapshotService
from app.core.config import settings


class DebugAgent(BaseAgent):
    """
    Debug agent that handles errors and manages rollback operations
    """

    def __init__(self):
        super().__init__(
            name="debug",
            description="Debugs errors and manages rollbacks"
        )
        self.snapshot_service = SnapshotService()

    async def execute(self, state: AgentState) -> AgentState:
        """
        Execute debug and rollback logic
        """
        self.log_action("starting", {
            "task_id": state["task_id"],
            "errors": state.get("errors", [])
        })

        try:
            # Analyze errors
            errors = state.get("errors", [])
            if not errors:
                self.log_action("no_errors", {})
                return state

            self.log_action("analyzing_errors", {"error_count": len(errors)})

            # Determine if rollback is needed
            rollback_needed = state.get("rollback_needed", False)

            if rollback_needed and settings.AUTO_ROLLBACK_ON_FAILURE:
                await self._execute_rollback(state)
            else:
                self.log_action("rollback_skipped", {
                    "auto_rollback": settings.AUTO_ROLLBACK_ON_FAILURE
                })

            # Update status
            state["status"] = "failed"

        except Exception as e:
            error_msg = f"Debug failed: {str(e)}"
            self.log_action("error", {"error": error_msg})
            state["errors"].append(error_msg)

        return state

    async def _execute_rollback(self, state: AgentState) -> None:
        """
        Execute rollback using stored snapshots
        """
        self.log_action("starting_rollback", {"task_id": state["task_id"]})

        snapshots = state.get("snapshots", [])

        if not snapshots:
            self.log_action("no_snapshots", {})
            return

        # Rollback in reverse order
        for snapshot in reversed(snapshots):
            try:
                await self.snapshot_service.execute_rollback(
                    snapshot_id=snapshot.get("id"),
                    task_id=state["task_id"]
                )
                self.log_action("rollback_step_completed", {
                    "snapshot_id": snapshot.get("id")
                })
            except Exception as e:
                self.log_action("rollback_step_failed", {
                    "snapshot_id": snapshot.get("id"),
                    "error": str(e)
                })
                state["errors"].append(f"Rollback failed: {str(e)}")

        state["rollback_needed"] = False
        self.log_action("rollback_completed", {
            "snapshots_rolled_back": len(snapshots)
        })
