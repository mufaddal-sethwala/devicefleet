"""Job scheduler service."""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.config import get_settings
from app.database import async_session_maker
from app.models.job import JobStatus

logger = logging.getLogger(__name__)


class JobScheduler:
    """Scheduler for running jobs and health checks.
    
    This scheduler manages:
    - Job queue processing
    - Device heartbeat health checks
    - Scheduled job execution
    - Job retry logic
    """

    def __init__(self):
        """Initialize the scheduler."""
        self.settings = get_settings()
        self.scheduler = AsyncIOScheduler()
        self._running = False
        self._current_job_task: Optional[asyncio.Task] = None

    def start(self) -> None:
        """Start the scheduler."""
        if self._running:
            return
        
        # Schedule job processing every 5 seconds
        self.scheduler.add_job(
            self._process_job_queue,
            IntervalTrigger(seconds=5),
            id="job_queue_processor",
            name="Process Job Queue",
            replace_existing=True,
        )
        
        # Schedule device heartbeats every 30 seconds
        self.scheduler.add_job(
            self._perform_heartbeats,
            IntervalTrigger(seconds=30),
            id="device_heartbeat",
            name="Device Heartbeat",
            replace_existing=True,
        )
        
        # Schedule health metrics update every 60 seconds
        self.scheduler.add_job(
            self._update_health_metrics,
            IntervalTrigger(seconds=60),
            id="health_metrics",
            name="Update Health Metrics",
            replace_existing=True,
        )
        
        self.scheduler.start()
        self._running = True
        logger.info("Job scheduler started")

    def stop(self) -> None:
        """Stop the scheduler."""
        if not self._running:
            return
        
        self.scheduler.shutdown(wait=False)
        self._running = False
        logger.info("Job scheduler stopped")

    async def _process_job_queue(self) -> None:
        """Process pending jobs in the queue."""
        try:
            async with async_session_maker() as db:
                from app.services.job_service import JobService
                from app.services.activity_service import ActivityService
                
                job_service = JobService(db)
                activity_service = ActivityService(db)
                
                # Get pending jobs
                pending_jobs = await job_service.get_pending_jobs()
                
                for job in pending_jobs[:5]:  # Process up to 5 jobs at a time
                    if job.status == JobStatus.PENDING:
                        job.status = JobStatus.QUEUED
                        await db.commit()
                    
                    logger.info(f"Executing job {job.id}: {job.name}")
                    
                    try:
                        await job_service.execute_job(job.id)
                        await activity_service.log_activity(
                            action="job_completed",
                            entity_type="job",
                            entity_id=job.id,
                            entity_name=job.name,
                            description=f"Job '{job.name}' completed successfully",
                        )
                    except Exception as e:
                        logger.error(f"Error executing job {job.id}: {e}")
                        await activity_service.log_activity(
                            action="job_failed",
                            entity_type="job",
                            entity_id=job.id,
                            entity_name=job.name,
                            description=f"Job '{job.name}' failed: {str(e)[:100]}",
                        )
                    
                    # Small delay between jobs
                    await asyncio.sleep(0.5)
                    
        except Exception as e:
            logger.error(f"Error processing job queue: {e}")

    async def _perform_heartbeats(self) -> None:
        """Perform heartbeat checks on all active devices."""
        try:
            async with async_session_maker() as db:
                from app.services.device_service import DeviceService
                
                device_service = DeviceService(db)
                devices = await device_service.get_all_devices()
                
                for device in devices:
                    try:
                        await device_service.perform_heartbeat(device.id)
                    except Exception as e:
                        logger.warning(f"Heartbeat failed for device {device.serial}: {e}")
                    
                    # Small delay between heartbeats
                    await asyncio.sleep(0.1)
                    
        except Exception as e:
            logger.error(f"Error performing heartbeats: {e}")

    async def _update_health_metrics(self) -> None:
        """Update health metrics for all online devices."""
        try:
            async with async_session_maker() as db:
                from app.services.device_service import DeviceService
                from app.models.device import DeviceStatus
                from sqlalchemy import select
                from app.models.device import Device
                
                device_service = DeviceService(db)
                
                # Get online devices
                result = await db.execute(
                    select(Device).where(
                        Device.is_active == True,
                        Device.status == DeviceStatus.ONLINE,
                    )
                )
                devices = result.scalars().all()
                
                for device in devices:
                    try:
                        await device_service.update_health_metrics(device.id)
                    except Exception as e:
                        logger.warning(f"Health metrics update failed for {device.serial}: {e}")
                    
                    await asyncio.sleep(0.2)
                    
        except Exception as e:
            logger.error(f"Error updating health metrics: {e}")

    @property
    def is_running(self) -> bool:
        """Check if scheduler is running."""
        return self._running


# Global scheduler instance
_scheduler: Optional[JobScheduler] = None


def get_scheduler() -> JobScheduler:
    """Get or create the global scheduler instance."""
    global _scheduler
    if _scheduler is None:
        _scheduler = JobScheduler()
    return _scheduler
