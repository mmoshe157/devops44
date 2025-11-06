"""
Kubernetes tool integration
"""
from typing import Dict, Any, Optional
from kubernetes import client, config
from kubernetes.client.exceptions import ApiException
import asyncio
import yaml

from app.core.config import settings


class KubernetesTool:
    """
    Kubernetes operations tool
    """

    def __init__(self):
        try:
            config.load_kube_config()
            self.core_v1 = client.CoreV1Api()
            self.apps_v1 = client.AppsV1Api()
        except Exception as e:
            print(f"Kubernetes client initialization failed: {e}")
            self.core_v1 = None
            self.apps_v1 = None

    async def apply_manifest(
        self,
        manifest: str,
        namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        Apply Kubernetes manifest

        Args:
            manifest: YAML manifest content
            namespace: Target namespace

        Returns:
            Apply result
        """
        if not self.core_v1:
            return {"error": "Kubernetes client not available"}

        try:
            # Parse YAML manifest
            docs = yaml.safe_load_all(manifest)

            results = []
            for doc in docs:
                if not doc:
                    continue

                kind = doc.get("kind")
                result = await self._apply_resource(doc, namespace)
                results.append({"kind": kind, "result": result})

            return {
                "status": "success",
                "resources_applied": len(results),
                "results": results
            }

        except Exception as e:
            return {"error": f"Kubernetes apply failed: {str(e)}"}

    async def _apply_resource(
        self,
        resource: Dict[str, Any],
        namespace: str
    ) -> Dict[str, Any]:
        """Apply a single Kubernetes resource"""
        kind = resource.get("kind")
        metadata = resource.get("metadata", {})
        name = metadata.get("name")

        try:
            loop = asyncio.get_event_loop()

            if kind == "Pod":
                result = await loop.run_in_executor(
                    None,
                    lambda: self.core_v1.create_namespaced_pod(namespace, resource)
                )
            elif kind == "Service":
                result = await loop.run_in_executor(
                    None,
                    lambda: self.core_v1.create_namespaced_service(namespace, resource)
                )
            elif kind == "Deployment":
                result = await loop.run_in_executor(
                    None,
                    lambda: self.apps_v1.create_namespaced_deployment(namespace, resource)
                )
            else:
                return {"error": f"Unsupported kind: {kind}"}

            return {"status": "created", "name": name}

        except ApiException as e:
            return {"error": str(e)}

    async def get_resource(
        self,
        resource_type: str,
        name: str = "",
        namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        Get Kubernetes resource(s)

        Args:
            resource_type: Type of resource (pod, service, deployment)
            name: Resource name (empty for list)
            namespace: Namespace

        Returns:
            Resource data
        """
        if not self.core_v1:
            return {"error": "Kubernetes client not available"}

        try:
            loop = asyncio.get_event_loop()

            if resource_type.lower() == "pod":
                if name:
                    result = await loop.run_in_executor(
                        None,
                        lambda: self.core_v1.read_namespaced_pod(name, namespace)
                    )
                else:
                    result = await loop.run_in_executor(
                        None,
                        lambda: self.core_v1.list_namespaced_pod(namespace)
                    )

            elif resource_type.lower() == "deployment":
                if name:
                    result = await loop.run_in_executor(
                        None,
                        lambda: self.apps_v1.read_namespaced_deployment(name, namespace)
                    )
                else:
                    result = await loop.run_in_executor(
                        None,
                        lambda: self.apps_v1.list_namespaced_deployment(namespace)
                    )
            else:
                return {"error": f"Unsupported resource type: {resource_type}"}

            return {"status": "success", "data": result.to_dict()}

        except ApiException as e:
            return {"error": str(e)}

    async def delete_resource(
        self,
        resource_type: str,
        name: str,
        namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        Delete Kubernetes resource

        Args:
            resource_type: Type of resource
            name: Resource name
            namespace: Namespace

        Returns:
            Deletion result
        """
        if not self.core_v1:
            return {"error": "Kubernetes client not available"}

        try:
            loop = asyncio.get_event_loop()

            if resource_type.lower() == "pod":
                await loop.run_in_executor(
                    None,
                    lambda: self.core_v1.delete_namespaced_pod(name, namespace)
                )
            elif resource_type.lower() == "deployment":
                await loop.run_in_executor(
                    None,
                    lambda: self.apps_v1.delete_namespaced_deployment(name, namespace)
                )
            else:
                return {"error": f"Unsupported resource type: {resource_type}"}

            return {"status": "deleted", "name": name}

        except ApiException as e:
            return {"error": str(e)}

    async def health_check(self) -> Dict[str, Any]:
        """
        Check Kubernetes cluster health

        Returns:
            Health status
        """
        if not self.core_v1:
            return {"status": "unhealthy", "error": "Kubernetes client not available"}

        try:
            loop = asyncio.get_event_loop()
            version = await loop.run_in_executor(
                None,
                lambda: client.VersionApi().get_code()
            )

            return {
                "status": "healthy",
                "version": version.git_version
            }

        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
