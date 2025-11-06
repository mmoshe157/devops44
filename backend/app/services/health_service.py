"""
Health monitoring service
"""
from typing import Dict, Any, List
from datetime import datetime

from app.tools.docker_tool import DockerTool
from app.tools.kubernetes_tool import KubernetesTool
from app.tools.terraform_tool import TerraformTool
from app.tools.ad_tool import ActiveDirectoryTool
from app.tools.m365_tool import Microsoft365Tool


class HealthService:
    """
    Service for monitoring system and component health
    """

    def __init__(self):
        # Initialize tools for health checks
        self.docker = DockerTool()
        self.kubernetes = KubernetesTool()
        self.terraform = TerraformTool()
        self.ad = ActiveDirectoryTool()
        self.m365 = Microsoft365Tool()

    async def check_all_components(self) -> Dict[str, Any]:
        """
        Check health of all system components

        Returns:
            Comprehensive health report
        """
        components = {}

        # Check DevOps tools
        components["docker"] = await self.docker.health_check()
        components["kubernetes"] = await self.kubernetes.health_check()
        components["terraform"] = await self.terraform.health_check()

        # Check IT tools
        components["active_directory"] = await self.ad.health_check()
        components["microsoft_365"] = await self.m365.health_check()

        # Determine overall status
        all_healthy = all(
            c.get("status") in ["healthy", "unconfigured"]
            for c in components.values()
        )

        return {
            "timestamp": datetime.utcnow().isoformat(),
            "overall_status": "healthy" if all_healthy else "degraded",
            "components": components
        }

    async def check_component(self, component_name: str) -> Dict[str, Any]:
        """
        Check health of a specific component

        Args:
            component_name: Name of component to check

        Returns:
            Component health status
        """
        tool_map = {
            "docker": self.docker,
            "kubernetes": self.kubernetes,
            "terraform": self.terraform,
            "active_directory": self.ad,
            "microsoft_365": self.m365,
        }

        tool = tool_map.get(component_name.lower())
        if not tool:
            return {"error": f"Unknown component: {component_name}"}

        return await tool.health_check()

    async def get_metrics(self) -> Dict[str, Any]:
        """
        Get system metrics for monitoring

        Returns:
            System metrics
        """
        # TODO: Implement actual metrics collection
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "tasks_total": 0,
            "tasks_running": 0,
            "tasks_completed": 0,
            "tasks_failed": 0
        }
