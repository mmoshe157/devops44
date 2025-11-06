"""
Docker tool integration
"""
from typing import Dict, Any, Optional
import docker
from docker.errors import DockerException
import asyncio

from app.core.config import settings


class DockerTool:
    """
    Docker operations tool
    """

    def __init__(self):
        try:
            self.client = docker.from_env()
        except DockerException as e:
            print(f"Docker client initialization failed: {e}")
            self.client = None

    async def build_image(
        self,
        dockerfile: str = "Dockerfile",
        tag: str = "latest",
        context: str = "."
    ) -> Dict[str, Any]:
        """
        Build a Docker image

        Args:
            dockerfile: Path to Dockerfile
            tag: Image tag
            context: Build context path

        Returns:
            Build result
        """
        if not self.client:
            return {"error": "Docker client not available"}

        try:
            # Run in thread pool since docker-py is synchronous
            loop = asyncio.get_event_loop()
            image, build_logs = await loop.run_in_executor(
                None,
                lambda: self.client.images.build(
                    path=context,
                    dockerfile=dockerfile,
                    tag=tag,
                    rm=True
                )
            )

            return {
                "status": "success",
                "image_id": image.id,
                "image_tag": tag,
                "logs": [log for log in build_logs]
            }

        except DockerException as e:
            return {"error": f"Docker build failed: {str(e)}"}

    async def run_container(
        self,
        image: str,
        name: Optional[str] = None,
        ports: Optional[Dict[str, int]] = None,
        env_vars: Optional[Dict[str, str]] = None,
        detach: bool = True
    ) -> Dict[str, Any]:
        """
        Run a Docker container

        Args:
            image: Image name with tag
            name: Container name
            ports: Port mappings
            env_vars: Environment variables
            detach: Run in detached mode

        Returns:
            Container run result
        """
        if not self.client:
            return {"error": "Docker client not available"}

        try:
            loop = asyncio.get_event_loop()
            container = await loop.run_in_executor(
                None,
                lambda: self.client.containers.run(
                    image,
                    name=name,
                    ports=ports or {},
                    environment=env_vars or {},
                    detach=detach
                )
            )

            return {
                "status": "success",
                "container_id": container.id,
                "container_name": container.name,
                "image": image
            }

        except DockerException as e:
            return {"error": f"Docker run failed: {str(e)}"}

    async def push_image(
        self,
        image: str,
        tag: str = "latest"
    ) -> Dict[str, Any]:
        """
        Push image to registry

        Args:
            image: Image name
            tag: Image tag

        Returns:
            Push result
        """
        if not self.client:
            return {"error": "Docker client not available"}

        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: self.client.images.push(image, tag=tag)
            )

            return {
                "status": "success",
                "image": f"{image}:{tag}",
                "result": result
            }

        except DockerException as e:
            return {"error": f"Docker push failed: {str(e)}"}

    async def list_containers(
        self,
        all: bool = False
    ) -> Dict[str, Any]:
        """
        List Docker containers

        Args:
            all: Include stopped containers

        Returns:
            Container list
        """
        if not self.client:
            return {"error": "Docker client not available"}

        try:
            loop = asyncio.get_event_loop()
            containers = await loop.run_in_executor(
                None,
                lambda: self.client.containers.list(all=all)
            )

            return {
                "status": "success",
                "containers": [
                    {
                        "id": c.id,
                        "name": c.name,
                        "status": c.status,
                        "image": c.image.tags[0] if c.image.tags else "unknown"
                    }
                    for c in containers
                ]
            }

        except DockerException as e:
            return {"error": f"Docker list failed: {str(e)}"}

    async def stop_container(
        self,
        container_id: str
    ) -> Dict[str, Any]:
        """
        Stop a running container

        Args:
            container_id: Container ID or name

        Returns:
            Stop result
        """
        if not self.client:
            return {"error": "Docker client not available"}

        try:
            loop = asyncio.get_event_loop()
            container = self.client.containers.get(container_id)
            await loop.run_in_executor(None, container.stop)

            return {
                "status": "success",
                "container_id": container_id
            }

        except DockerException as e:
            return {"error": f"Docker stop failed: {str(e)}"}

    async def health_check(self) -> Dict[str, Any]:
        """
        Check Docker daemon health

        Returns:
            Health status
        """
        if not self.client:
            return {"status": "unhealthy", "error": "Docker client not available"}

        try:
            loop = asyncio.get_event_loop()
            info = await loop.run_in_executor(None, self.client.info)

            return {
                "status": "healthy",
                "version": self.client.version().get("Version"),
                "containers_running": info.get("ContainersRunning", 0),
                "images": info.get("Images", 0)
            }

        except DockerException as e:
            return {"status": "unhealthy", "error": str(e)}
