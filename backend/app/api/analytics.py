"""Analytics API endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.analytics import AnalyticsResponse, DeviceAnalytics, JobAnalytics
from app.services.device_service import DeviceService
from app.services.job_service import JobService
from app.services.activity_service import ActivityService

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("", response_model=AnalyticsResponse)
async def get_analytics(db: AsyncSession = Depends(get_db)):
    """Get combined device and job analytics."""
    device_service = DeviceService(db)
    job_service = JobService(db)
    
    device_stats = await device_service.get_device_stats()
    job_stats = await job_service.get_job_stats()
    
    return AnalyticsResponse(
        devices=DeviceAnalytics(
            total_devices=device_stats["total_devices"],
            online_devices=device_stats["online_devices"],
            offline_devices=device_stats["offline_devices"],
            busy_devices=device_stats["busy_devices"],
            error_devices=device_stats["error_devices"],
            physical_devices=device_stats["physical_devices"],
            emulators=device_stats["emulators"],
            simulated_devices=device_stats["simulated_devices"],
            avg_battery_level=device_stats["avg_battery_level"],
            avg_storage_used_percent=None,
        ),
        jobs=JobAnalytics(
            total_jobs=job_stats["total_jobs"],
            pending_jobs=job_stats["pending_jobs"],
            running_jobs=job_stats["running_jobs"],
            completed_jobs=job_stats["completed_jobs"],
            failed_jobs=job_stats["failed_jobs"],
            cancelled_jobs=job_stats["cancelled_jobs"],
            success_rate=job_stats["success_rate"],
            avg_duration_seconds=None,
            jobs_last_24h=job_stats["jobs_last_24h"],
            jobs_last_7d=job_stats["jobs_last_7d"],
        ),
    )


@router.get("/devices")
async def get_device_analytics(db: AsyncSession = Depends(get_db)):
    """Get detailed device analytics."""
    device_service = DeviceService(db)
    return await device_service.get_device_stats()


@router.get("/jobs")
async def get_job_analytics(db: AsyncSession = Depends(get_db)):
    """Get detailed job analytics."""
    job_service = JobService(db)
    return await job_service.get_job_stats()


@router.get("/activity/counts")
async def get_activity_counts(
    hours: int = 24,
    db: AsyncSession = Depends(get_db),
):
    """Get activity counts by action for the last N hours."""
    activity_service = ActivityService(db)
    return await activity_service.get_activity_counts(hours=hours)


@router.get("/activity/hourly")
async def get_hourly_activity(
    hours: int = 24,
    db: AsyncSession = Depends(get_db),
):
    """Get hourly activity counts."""
    activity_service = ActivityService(db)
    return await activity_service.get_hourly_activity(hours=hours)
