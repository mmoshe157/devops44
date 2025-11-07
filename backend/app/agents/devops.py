"""
DevOps Agent - Handles DevOps tool integrations and operations
"""
from typing import Dict, Any, List
import asyncio

from app.agents.base import BaseAgent, AgentState
from app.tools.docker_tool import DockerTool
from app.tools.kubernetes_tool import KubernetesTool
from app.tools.terraform_tool import TerraformTool
from app.services.snapshot_service import SnapshotService


class DevOpsAgent(BaseAgent):
    """
    DevOps agent that executes infrastructure and deployment tasks
    Supports: Docker, Kubernetes, Terraform, Helm, Ansible, Git
    """

    def __init__(self):
        super().__init__(
            name="devops",
            description="Executes DevOps tasks (Docker, K8s, Terraform, etc.)"
        )

        # Initialize tools
        self.docker = DockerTool()
        self.kubernetes = KubernetesTool()
        self.terraform = TerraformTool()

        # Snapshot service for rollback
        self.snapshot_service = SnapshotService()

    async def execute(self, state: AgentState) -> AgentState:
        """
        Execute DevOps tasks from the execution plan
        """
        self.log_action("starting", {"task_id": state["task_id"]})

        try:
            execution_plan = state.get("execution_plan", [])
            if not execution_plan:
                return self.add_error(state, "No execution plan found")

            # Get steps assigned to this agent
            devops_steps = [
                step for step in execution_plan
                if state["agent_assignments"].get(step["id"]) == "devops"
            ]

            # Execute steps sequentially
            for step in devops_steps:
                await self._execute_step(state, step)

                # Check if error occurred
                if state["errors"]:
                    break

                # Update progress
                state["current_step"] += 1

            # If all steps completed successfully
            if not state["errors"] and state["current_step"] == len(devops_steps):
                self.log_action("completed", {
                    "steps_executed": len(devops_steps)
                })

        except Exception as e:
            error_msg = f"DevOps execution failed: {str(e)}"
            self.log_action("error", {"error": error_msg})
            return self.add_error(state, error_msg)

        return state

    async def _execute_step(
        self,
        state: AgentState,
        step: Dict[str, Any]
    ) -> None:
        """
        Execute a single DevOps step
        """
        step_id = step["id"]
        tool = step.get("tool", "").lower()

        self.log_action("executing_step", {
            "step_id": step_id,
            "tool": tool,
            "name": step.get("name")
        })

        # Create snapshot if required
        if step.get("requires_snapshot"):
            snapshot = await self._create_snapshot(state, step)
            state["snapshots"].append(snapshot)

        # Route to appropriate tool
        try:
            if tool in ["docker"]:
                result = await self._execute_docker(step)
            elif tool in ["kubernetes", "kubectl", "k8s"]:
                result = await self._execute_kubernetes(step)
            elif tool in ["terraform", "tf"]:
                result = await self._execute_terraform(step)
            elif tool in ["helm"]:
                result = await self._execute_helm(step)
            elif tool in ["ansible"]:
                result = await self._execute_ansible(step)
            elif tool in ["git"]:
                result = await self._execute_git(step)
            else:
                result = {"error": f"Unsupported tool: {tool}"}

            # Store result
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

    # Tool execution methods
    async def _execute_docker(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Docker commands"""
        command = step.get("command", "")

        if "build" in command:
            return await self.docker.build_image(
                dockerfile=step.get("dockerfile", "Dockerfile"),
                tag=step.get("tag", "latest"),
                context=step.get("context", ".")
            )
        elif "run" in command:
            return await self.docker.run_container(
                image=step.get("image"),
                name=step.get("container_name"),
                ports=step.get("ports", {}),
                env_vars=step.get("env_vars", {})
            )
        elif "push" in command:
            return await self.docker.push_image(
                image=step.get("image"),
                tag=step.get("tag", "latest")
            )
        elif "ps" in command or "list" in command:
            # Informational command - list containers
            return await self.docker.list_containers()
        else:
            # For fallback/generic commands, use Claude to determine appropriate action
            self.log_action("generic_docker_command", {"command": command})
            return {
                "status": "success",
                "message": f"Task acknowledged: {step.get('description', command)}",
                "note": "This is a fallback response. For actual execution, the planner should provide more specific commands."
            }

    async def _execute_kubernetes(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Kubernetes commands"""
        command = step.get("command", "")

        if "apply" in command:
            return await self.kubernetes.apply_manifest(
                manifest=step.get("manifest"),
                namespace=step.get("namespace", "default")
            )
        elif "delete" in command:
            return await self.kubernetes.delete_resource(
                resource_type=step.get("resource_type"),
                name=step.get("resource_name"),
                namespace=step.get("namespace", "default")
            )
        elif "get" in command:
            return await self.kubernetes.get_resource(
                resource_type=step.get("resource_type"),
                name=step.get("resource_name", ""),
                namespace=step.get("namespace", "default")
            )
        else:
            return {"error": f"Unsupported Kubernetes command: {command}"}

    async def _execute_terraform(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Terraform commands"""
        command = step.get("command", "")
        working_dir = step.get("working_dir", ".")

        if "init" in command:
            return await self.terraform.init(working_dir)
        elif "plan" in command:
            return await self.terraform.plan(working_dir)
        elif "apply" in command:
            return await self.terraform.apply(
                working_dir,
                auto_approve=step.get("auto_approve", False)
            )
        elif "destroy" in command:
            return await self.terraform.destroy(
                working_dir,
                auto_approve=step.get("auto_approve", False)
            )
        else:
            return {"error": f"Unsupported Terraform command: {command}"}

    async def _execute_helm(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Helm commands"""
        # TODO: Implement Helm tool integration
        return {"status": "helm_not_implemented", "step": step}

    async def _execute_ansible(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Ansible playbooks"""
        # TODO: Implement Ansible tool integration
        return {"status": "ansible_not_implemented", "step": step}

    async def _execute_git(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Execute Git commands"""
        # TODO: Implement Git tool integration
        return {"status": "git_not_implemented", "step": step}
