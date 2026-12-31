"""API routers for DeviceFleet."""

from app.api.devices import router as devices_router
from app.api.jobs import router as jobs_router
from app.api.groups import router as groups_router
from app.api.analytics import router as analytics_router
from app.api.activity import router as activity_router

__all__ = [
    "devices_router",
    "jobs_router",
    "groups_router",
    "analytics_router",
    "activity_router",
]
