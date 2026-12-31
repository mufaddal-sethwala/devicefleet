"""Pydantic schemas for API request/response validation."""

from app.schemas.device import (
    DeviceBase,
    DeviceCreate,
    DeviceUpdate,
    DeviceResponse,
    DeviceHealthMetrics,
    DeviceGroupBase,
    DeviceGroupCreate,
    DeviceGroupUpdate,
    DeviceGroupResponse,
)
from app.schemas.job import (
    JobBase,
    JobCreate,
    JobUpdate,
    JobResponse,
    JobStepCreate,
    JobStepResponse,
    JobLogResponse,
)
from app.schemas.activity import ActivityLogResponse
from app.schemas.analytics import AnalyticsResponse, DeviceAnalytics, JobAnalytics

__all__ = [
    "DeviceBase",
    "DeviceCreate",
    "DeviceUpdate",
    "DeviceResponse",
    "DeviceHealthMetrics",
    "DeviceGroupBase",
    "DeviceGroupCreate",
    "DeviceGroupUpdate",
    "DeviceGroupResponse",
    "JobBase",
    "JobCreate",
    "JobUpdate",
    "JobResponse",
    "JobStepCreate",
    "JobStepResponse",
    "JobLogResponse",
    "ActivityLogResponse",
    "AnalyticsResponse",
    "DeviceAnalytics",
    "JobAnalytics",
]
