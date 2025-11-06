"""
IT Agent - Handles IT operations and administration tasks
"""
from typing import Dict, Any
import asyncio

from app.agents.base import BaseAgent, AgentState
from app.tools.ad_tool import ActiveDirectoryTool
from app.tools.m365_tool import Microsoft365Tool
from app.tools.ldap_tool import LDAPTool
from app.services.snapshot_service import SnapshotService


class ITAgent(BaseAgent):
    """
    IT agent that executes IT administration tasks
    Supports: Active Directory, M365, LDAP, ServiceNow, Email
    """

    def __init__(self):
        super().__init__(
            name="it",
            description="Executes IT tasks (AD, M365, LDAP, etc.)"
        )

        # Initialize tools
        self.ad = ActiveDirectoryTool()
        self.m365 = Microsoft365Tool()
        self.ldap = LDAPTool()

        # Snapshot service
        self.snapshot_service = SnapshotService()

    async def execute(self, state: AgentState) -> AgentState:
        """
        Execute IT tasks from the execution plan
        """
        self.log_action("starting", {"task_id": state["task_id"]})

        try:
            execution_plan = state.get("execution_plan", [])
            if not execution_plan:
                return self.add_error(state, "No execution plan found")

            # Get steps assigned to this agent
            it_steps = [
                step for step in execution_plan
                if state["agent_assignments"].get(step["id"]) == "it"
            ]

            # Execute steps sequentially
            for step in it_steps:
                await self._execute_step(state, step)

                if state["errors"]:
                    break

                state["current_step"] += 1

            if not state["errors"] and state["current_step"] == len(it_steps):
                self.log_action("completed", {
                    "steps_executed": len(it_steps)
                })

        except Exception as e:
            error_msg = f"IT execution failed: {str(e)}"
            self.log_action("error", {"error": error_msg})
            return self.add_error(state, error_msg)

        return state

    async def _execute_step(
        self,
        state: AgentState,
        step: Dict[str, Any]
    ) -> None:
        """
        Execute a single IT step
        """
        step_id = step["id"]
        tool = step.get("tool", "").lower()

        self.log_action("executing_step", {
            "step_id": step_id,
            "tool": tool
        })

        # Create snapshot if required
        if step.get("requires_snapshot"):
            snapshot = await self._create_snapshot(state, step)
            state["snapshots"].append(snapshot)

        # Route to appropriate tool
        try:
            if tool in ["ad", "activedirectory"]:
                result = await self._execute_ad(step)
            elif tool in ["m365", "microsoft365", "office365"]:
                result = await self._execute_m365(step)
            elif tool in ["ldap"]:
                result = await self._execute_ldap(step)
            elif tool in ["servicenow"]:
                result = await self._execute_servicenow(step)
            else:
                result = {"error": f"Unsupported tool: {tool}"}

            if "error" in result:
                state["errors"].append(f"Step {step_id} failed: {result['error']}")
            else:
                self.add_result(state, step_id, result)

        except Exception as e:
            state["errors"].append(f"Step {step_id} failed: {str(e)}")

    async def _create_snapshot(
        self,
        state: AgentState,
        step: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create a snapshot before executing a step
        """
        snapshot = await self.snapshot_service.create_snapshot(
            task_id=state["task_id"],
            step_id=step["id"],
            snapshot_type=step.get("tool", "unknown"),
            resources=step.get("resources", []),
            rollback_commands=step.get("rollback", "")
        )
        return snapshot

    async def _execute_ad(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Active Directory commands"""
        command = step.get("command", "")

        if "create user" in command.lower():
            return await self.ad.create_user(
                username=step.get("username"),
                password=step.get("password"),
                email=step.get("email"),
                first_name=step.get("first_name"),
                last_name=step.get("last_name"),
                ou=step.get("ou")
            )
        elif "create group" in command.lower():
            return await self.ad.create_group(
                name=step.get("group_name"),
                description=step.get("description"),
                ou=step.get("ou")
            )
        elif "add to group" in command.lower():
            return await self.ad.add_user_to_group(
                username=step.get("username"),
                group_name=step.get("group_name")
            )
        else:
            return {"error": f"Unsupported AD command: {command}"}

    async def _execute_m365(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Microsoft 365 commands"""
        command = step.get("command", "")

        if "create mailbox" in command.lower():
            return await self.m365.create_mailbox(
                email=step.get("email"),
                display_name=step.get("display_name"),
                mailbox_type=step.get("mailbox_type", "user")
            )
        elif "assign license" in command.lower():
            return await self.m365.assign_license(
                user_id=step.get("user_id"),
                sku_id=step.get("sku_id")
            )
        else:
            return {"error": f"Unsupported M365 command: {command}"}

    async def _execute_ldap(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute LDAP commands"""
        command = step.get("command", "")

        if "search" in command.lower():
            return await self.ldap.search(
                base_dn=step.get("base_dn"),
                filter=step.get("filter"),
                attributes=step.get("attributes", [])
            )
        else:
            return {"error": f"Unsupported LDAP command: {command}"}

    async def _execute_servicenow(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute ServiceNow commands"""
        # TODO: Implement ServiceNow integration
        return {"status": "servicenow_not_implemented", "step": step}
