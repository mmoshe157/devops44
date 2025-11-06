"""
Health monitoring API endpoints
"""
from fastapi import APIRouter
from app.services.health_service import HealthService

router = APIRouter()


@router.get("/health")
async def get_health():
    """
    Get comprehensive system health status
    """
    health_service = HealthService()
    return await health_service.check_all_components()


@router.get("/health/components/{component_name}")
async def get_component_health(component_name: str):
    """
    Get health status of a specific component
    """
    health_service = HealthService()
    return await health_service.check_component(component_name)


@router.get("/health/dashboard")
async def get_dashboard_metrics():
    """
    Get aggregated metrics for dashboard
    """
    health_service = HealthService()
    health = await health_service.check_all_components()
    metrics = await health_service.get_metrics()

    return {
        "health": health,
        "metrics": metrics
    }
