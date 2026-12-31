"""Pydantic schemas for analytics data."""

from typing import Optional

from pydantic import BaseModel


class DeviceAnalytics(BaseModel):
    """Device fleet analytics."""

    total_devices: int
    online_devices: int
    offline_devices: int
    busy_devices: int
    error_devices: int
    physical_devices: int
    emulators: int
    simulated_devices: int
    avg_battery_level: Optional[float] = None
    avg_storage_used_percent: Optional[float] = None


class JobAnalytics(BaseModel):
    """Job execution analytics."""

    total_jobs: int
    pending_jobs: int
    running_jobs: int
    completed_jobs: int
    failed_jobs: int
    cancelled_jobs: int
    success_rate: float
    avg_duration_seconds: Optional[float] = None
    jobs_last_24h: int
    jobs_last_7d: int


class AnalyticsResponse(BaseModel):
    """Combined analytics response."""

    devices: DeviceAnalytics
    jobs: JobAnalytics
