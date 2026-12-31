"""Job execution service."""

import asyncio
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.adapters import get_device_adapter
from app.models.device import Device, DeviceStatus
from app.models.job import Job, JobLog, JobStep, JobStatus, JobType, StepStatus
from app.schemas.job import JobCreate, JobUpdate

logger = logging.getLogger(__name__)


class JobService:
    """Service for managing and executing jobs."""

    def __init__(self, db: AsyncSession):
        """Initialize with database session."""
        self.db = db
        self.adapter = get_device_adapter()

    async def get_all_jobs(
        self,
        status: Optional[JobStatus] = None,
        device_id: Optional[int] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Job]:
        """Get all jobs with optional filtering."""
        query = select(Job).options(
            selectinload(Job.steps),
            selectinload(Job.logs),
        )
        
        if status:
            query = query.where(Job.status == status)
        if device_id:
            query = query.where(Job.device_id == device_id)
        
        query = query.order_by(Job.created_at.desc()).limit(limit).offset(offset)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_job(self, job_id: int) -> Optional[Job]:
        """Get a job by ID."""
        result = await self.db.execute(
            select(Job)
            .options(selectinload(Job.steps), selectinload(Job.logs))
            .where(Job.id == job_id)
        )
        return result.scalar_one_or_none()

    async def create_job(self, data: JobCreate) -> Job:
        """Create a new job."""
        job = Job(
            name=data.name,
            description=data.description,
            job_type=data.job_type,
            config=data.config,
            device_id=data.device_id,
            group_id=data.group_id,
            scheduled_at=data.scheduled_at,
            priority=data.priority,
            max_retries=data.max_retries,
            retry_delay_seconds=data.retry_delay_seconds,
            timeout_seconds=data.timeout_seconds,
            total_steps=max(len(data.steps), 1),
        )
        self.db.add(job)
        await self.db.flush()
        
        # Create job steps
        for i, step_data in enumerate(data.steps):
            step = JobStep(
                job_id=job.id,
                name=step_data.name,
                step_type=step_data.step_type,
                order=step_data.order if step_data.order >= 0 else i,
                config=step_data.config,
            )
            self.db.add(step)
        
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def update_job(self, job_id: int, data: JobUpdate) -> Optional[Job]:
        """Update a job."""
        job = await self.get_job(job_id)
        if not job:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(job, field, value)
        
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def delete_job(self, job_id: int) -> bool:
        """Delete a job."""
        job = await self.get_job(job_id)
        if not job:
            return False
        
        await self.db.delete(job)
        await self.db.commit()
        return True

    async def cancel_job(self, job_id: int) -> Optional[Job]:
        """Cancel a pending or running job."""
        job = await self.get_job(job_id)
        if not job:
            return None
        
        if job.status in [JobStatus.PENDING, JobStatus.QUEUED, JobStatus.RUNNING]:
            job.status = JobStatus.CANCELLED
            job.completed_at = datetime.now(timezone.utc)
            await self.add_log(job_id, "warn", "Job cancelled by user")
            await self.db.commit()
            await self.db.refresh(job)
        
        return job

    async def retry_job(self, job_id: int) -> Optional[Job]:
        """Retry a failed job."""
        job = await self.get_job(job_id)
        if not job or not job.can_retry:
            return None
        
        job.status = JobStatus.QUEUED
        job.retry_count += 1
        job.error_message = None
        job.completed_at = None
        
        # Reset step statuses
        for step in job.steps:
            if step.status in [StepStatus.FAILED, StepStatus.SKIPPED]:
                step.status = StepStatus.PENDING
                step.started_at = None
                step.completed_at = None
                step.error_message = None
        
        await self.add_log(job_id, "info", f"Job retry #{job.retry_count}")
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def add_log(
        self,
        job_id: int,
        level: str,
        message: str,
        step_id: Optional[int] = None,
        metadata: Optional[dict] = None,
    ) -> JobLog:
        """Add a log entry to a job."""
        log = JobLog(
            job_id=job_id,
            level=level,
            message=message,
            step_id=step_id,
            metadata=metadata,
        )
        self.db.add(log)
        await self.db.commit()
        return log

    async def get_job_logs(self, job_id: int) -> list[JobLog]:
        """Get all logs for a job."""
        result = await self.db.execute(
            select(JobLog)
            .where(JobLog.job_id == job_id)
            .order_by(JobLog.created_at)
        )
        return list(result.scalars().all())

    async def execute_job(self, job_id: int) -> Job:
        """Execute a job on its assigned device."""
        job = await self.get_job(job_id)
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        # Get device
        if job.device_id:
            result = await self.db.execute(
                select(Device).where(Device.id == job.device_id)
            )
            device = result.scalar_one_or_none()
        else:
            device = None
        
        # Update job status
        job.status = JobStatus.RUNNING
        job.started_at = datetime.now(timezone.utc)
        await self.add_log(job_id, "info", f"Job started: {job.name}")
        await self.db.commit()
        
        try:
            # Execute based on job type
            if job.job_type == JobType.APK_INSTALL:
                await self._execute_apk_install(job, device)
            elif job.job_type == JobType.RUN_SCRIPT:
                await self._execute_run_script(job, device)
            elif job.job_type == JobType.CAPTURE_LOGCAT:
                await self._execute_capture_logcat(job, device)
            elif job.job_type == JobType.SCREENSHOT:
                await self._execute_screenshot(job, device)
            elif job.job_type == JobType.REBOOT:
                await self._execute_reboot(job, device)
            elif job.job_type == JobType.UI_ASSERTION:
                await self._execute_ui_assertion(job, device)
            elif job.job_type == JobType.CUSTOM:
                await self._execute_custom(job, device)
            
            # Job completed successfully
            job.status = JobStatus.COMPLETED
            job.completed_at = datetime.now(timezone.utc)
            job.progress = 100.0
            await self.add_log(job_id, "info", "Job completed successfully")
            
        except Exception as e:
            # Job failed
            job.status = JobStatus.FAILED
            job.completed_at = datetime.now(timezone.utc)
            job.error_message = str(e)
            await self.add_log(job_id, "error", f"Job failed: {e}")
            
            # Schedule retry if possible
            if job.can_retry:
                job.status = JobStatus.QUEUED
                job.completed_at = None
                await self.add_log(
                    job_id, "info",
                    f"Job will be retried in {job.retry_delay_seconds}s"
                )
        
        # Update device status
        if device:
            device.status = DeviceStatus.ONLINE
        
        await self.db.commit()
        await self.db.refresh(job)
        return job

    async def _execute_apk_install(self, job: Job, device: Optional[Device]) -> None:
        """Execute APK installation job."""
        if not device:
            raise ValueError("Device required for APK install")
        
        apk_path = job.config.get("apk_path") if job.config else None
        if not apk_path:
            raise ValueError("APK path not specified in job config")
        
        await self.add_log(job.id, "info", f"Installing APK: {apk_path}")
        result = await self.adapter.install_apk(device.serial, apk_path)
        
        if not result.success:
            raise Exception(f"APK install failed: {result.stderr}")
        
        job.result = {"output": result.stdout}

    async def _execute_run_script(self, job: Job, device: Optional[Device]) -> None:
        """Execute shell script job."""
        if not device:
            raise ValueError("Device required for script execution")
        
        script = job.config.get("script") if job.config else None
        if not script:
            raise ValueError("Script not specified in job config")
        
        await self.add_log(job.id, "info", f"Running script: {script[:100]}...")
        result = await self.adapter.run_shell_command(device.serial, script)
        
        if not result.success:
            raise Exception(f"Script failed: {result.stderr}")
        
        job.result = {"output": result.stdout, "exit_code": result.exit_code}

    async def _execute_capture_logcat(self, job: Job, device: Optional[Device]) -> None:
        """Execute logcat capture job."""
        if not device:
            raise ValueError("Device required for logcat capture")
        
        lines = job.config.get("lines", 1000) if job.config else 1000
        filter_spec = job.config.get("filter") if job.config else None
        
        await self.add_log(job.id, "info", f"Capturing {lines} lines of logcat")
        result = await self.adapter.capture_logcat(device.serial, lines, filter_spec)
        
        if not result.success:
            raise Exception(f"Logcat capture failed: {result.stderr}")
        
        job.result = {"logcat": result.stdout}

    async def _execute_screenshot(self, job: Job, device: Optional[Device]) -> None:
        """Execute screenshot capture job."""
        if not device:
            raise ValueError("Device required for screenshot")
        
        await self.add_log(job.id, "info", "Capturing screenshot")
        capture = await self.adapter.capture_screenshot(device.serial)
        
        if not capture:
            raise Exception("Screenshot capture failed")
        
        # Store as base64 in result
        import base64
        job.result = {
            "screenshot_base64": base64.b64encode(capture.data).decode(),
            "width": capture.width,
            "height": capture.height,
        }

    async def _execute_reboot(self, job: Job, device: Optional[Device]) -> None:
        """Execute device reboot job."""
        if not device:
            raise ValueError("Device required for reboot")
        
        mode = job.config.get("mode", "normal") if job.config else "normal"
        
        await self.add_log(job.id, "info", f"Rebooting device in {mode} mode")
        result = await self.adapter.reboot(device.serial, mode)
        
        if not result.success:
            raise Exception(f"Reboot failed: {result.stderr}")
        
        job.result = {"message": "Device rebooting"}

    async def _execute_ui_assertion(self, job: Job, device: Optional[Device]) -> None:
        """Execute UI assertion job using OCR."""
        if not device:
            raise ValueError("Device required for UI assertion")
        
        expected_text = job.config.get("expected_text") if job.config else None
        if not expected_text:
            raise ValueError("Expected text not specified in job config")
        
        await self.add_log(job.id, "info", f"Asserting UI contains: {expected_text}")
        
        # Capture screenshot
        capture = await self.adapter.capture_screenshot(device.serial)
        if not capture:
            raise Exception("Screenshot capture failed")
        
        # Perform OCR
        from app.services.ocr_service import OCRService
        ocr = OCRService()
        detected_text = await ocr.extract_text(capture.data)
        
        # Check assertion
        found = expected_text.lower() in detected_text.lower()
        job.result = {
            "expected": expected_text,
            "detected_text": detected_text[:500],  # Truncate for storage
            "assertion_passed": found,
        }
        
        if not found:
            raise Exception(f"UI assertion failed: '{expected_text}' not found in screen")

    async def _execute_custom(self, job: Job, device: Optional[Device]) -> None:
        """Execute custom job steps."""
        for i, step in enumerate(sorted(job.steps, key=lambda s: s.order)):
            job.current_step = i + 1
            job.progress = (i / job.total_steps) * 100
            
            step.status = StepStatus.RUNNING
            step.started_at = datetime.now(timezone.utc)
            await self.add_log(job.id, "info", f"Executing step: {step.name}", step.id)
            await self.db.commit()
            
            try:
                # Execute step based on type
                await self._execute_step(step, device)
                step.status = StepStatus.COMPLETED
                step.completed_at = datetime.now(timezone.utc)
            except Exception as e:
                step.status = StepStatus.FAILED
                step.completed_at = datetime.now(timezone.utc)
                step.error_message = str(e)
                raise
            
            await self.db.commit()

    async def _execute_step(self, step: JobStep, device: Optional[Device]) -> None:
        """Execute a single job step."""
        if step.step_type == "shell":
            if not device:
                raise ValueError("Device required for shell step")
            command = step.config.get("command") if step.config else None
            if command:
                result = await self.adapter.run_shell_command(device.serial, command)
                step.result = {"output": result.stdout}
                if not result.success:
                    raise Exception(result.stderr)
        elif step.step_type == "wait":
            delay = step.config.get("seconds", 1) if step.config else 1
            await asyncio.sleep(delay)
            step.result = {"waited_seconds": delay}
        elif step.step_type == "screenshot":
            if not device:
                raise ValueError("Device required for screenshot step")
            capture = await self.adapter.capture_screenshot(device.serial)
            if capture:
                import base64
                step.result = {"screenshot_base64": base64.b64encode(capture.data).decode()[:1000]}

    async def get_pending_jobs(self) -> list[Job]:
        """Get jobs that are ready to be executed."""
        now = datetime.now(timezone.utc)
        result = await self.db.execute(
            select(Job)
            .where(
                and_(
                    Job.status.in_([JobStatus.PENDING, JobStatus.QUEUED]),
                    (Job.scheduled_at == None) | (Job.scheduled_at <= now),
                )
            )
            .order_by(Job.priority.desc(), Job.created_at)
        )
        return list(result.scalars().all())

    async def get_job_stats(self) -> dict:
        """Get job statistics."""
        now = datetime.now(timezone.utc)
        day_ago = now - timedelta(days=1)
        week_ago = now - timedelta(days=7)
        
        result = await self.db.execute(
            select(
                func.count(Job.id).label("total"),
                func.count(Job.id).filter(Job.status == JobStatus.PENDING).label("pending"),
                func.count(Job.id).filter(Job.status == JobStatus.RUNNING).label("running"),
                func.count(Job.id).filter(Job.status == JobStatus.COMPLETED).label("completed"),
                func.count(Job.id).filter(Job.status == JobStatus.FAILED).label("failed"),
                func.count(Job.id).filter(Job.status == JobStatus.CANCELLED).label("cancelled"),
                func.count(Job.id).filter(Job.created_at >= day_ago).label("last_24h"),
                func.count(Job.id).filter(Job.created_at >= week_ago).label("last_7d"),
            )
        )
        row = result.one()
        
        # Calculate success rate
        finished = row.completed + row.failed
        success_rate = (row.completed / finished * 100) if finished > 0 else 0
        
        return {
            "total_jobs": row.total,
            "pending_jobs": row.pending,
            "running_jobs": row.running,
            "completed_jobs": row.completed,
            "failed_jobs": row.failed,
            "cancelled_jobs": row.cancelled,
            "success_rate": round(success_rate, 1),
            "jobs_last_24h": row.last_24h,
            "jobs_last_7d": row.last_7d,
        }
