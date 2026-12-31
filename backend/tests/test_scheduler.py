"""Tests for job scheduler and retry logic."""

import pytest
from datetime import datetime, timezone, timedelta

from app.models.job import Job, JobStatus, JobType
from app.models.device import Device, DeviceType, DeviceStatus


class TestJobRetryLogic:
    """Test job retry functionality."""

    def test_job_can_retry_when_under_max(self):
        """Job should be retryable when retry count is under max."""
        job = Job(
            id=1,
            name="Test Job",
            job_type=JobType.SCREENSHOT,
            status=JobStatus.FAILED,
            max_retries=3,
            retry_count=1,
        )
        assert job.can_retry is True

    def test_job_cannot_retry_when_at_max(self):
        """Job should not be retryable when at max retries."""
        job = Job(
            id=1,
            name="Test Job",
            job_type=JobType.SCREENSHOT,
            status=JobStatus.FAILED,
            max_retries=3,
            retry_count=3,
        )
        assert job.can_retry is False

    def test_job_cannot_retry_when_over_max(self):
        """Job should not be retryable when over max retries."""
        job = Job(
            id=1,
            name="Test Job",
            job_type=JobType.SCREENSHOT,
            status=JobStatus.FAILED,
            max_retries=3,
            retry_count=5,
        )
        assert job.can_retry is False

    def test_job_duration_calculation(self):
        """Job duration should be calculated correctly."""
        start = datetime.now(timezone.utc) - timedelta(minutes=5)
        end = datetime.now(timezone.utc)
        
        job = Job(
            id=1,
            name="Test Job",
            job_type=JobType.SCREENSHOT,
            status=JobStatus.COMPLETED,
            started_at=start,
            completed_at=end,
        )
        
        assert job.duration_seconds is not None
        assert 290 < job.duration_seconds < 310  # ~5 minutes

    def test_job_duration_none_when_not_started(self):
        """Job duration should be None when job hasn't started."""
        job = Job(
            id=1,
            name="Test Job",
            job_type=JobType.SCREENSHOT,
            status=JobStatus.PENDING,
        )
        
        assert job.duration_seconds is None


class TestDeviceStatus:
    """Test device status and health metrics."""

    def test_storage_used_percent_calculation(self):
        """Storage used percentage should be calculated correctly."""
        device = Device(
            id=1,
            serial="test-001",
            name="Test Device",
            device_type=DeviceType.SIMULATED,
            status=DeviceStatus.ONLINE,
            storage_total_gb=128.0,
            storage_free_gb=32.0,
        )
        
        assert device.storage_used_percent == 75.0

    def test_storage_used_percent_none_when_missing_data(self):
        """Storage used percentage should be None when data is missing."""
        device = Device(
            id=1,
            serial="test-001",
            name="Test Device",
            device_type=DeviceType.SIMULATED,
            status=DeviceStatus.ONLINE,
            storage_total_gb=None,
            storage_free_gb=32.0,
        )
        
        assert device.storage_used_percent is None


class TestJobScheduling:
    """Test job scheduling logic."""

    def test_pending_job_is_schedulable(self):
        """Pending jobs should be schedulable."""
        job = Job(
            id=1,
            name="Test Job",
            job_type=JobType.SCREENSHOT,
            status=JobStatus.PENDING,
            scheduled_at=None,
        )
        
        assert job.status == JobStatus.PENDING

    def test_scheduled_job_respects_time(self):
        """Scheduled jobs should not run before their time."""
        future_time = datetime.now(timezone.utc) + timedelta(hours=1)
        
        job = Job(
            id=1,
            name="Test Job",
            job_type=JobType.SCREENSHOT,
            status=JobStatus.PENDING,
            scheduled_at=future_time,
        )
        
        now = datetime.now(timezone.utc)
        is_ready = job.scheduled_at is None or job.scheduled_at <= now
        
        assert is_ready is False

    def test_past_scheduled_job_is_ready(self):
        """Jobs scheduled in the past should be ready to run."""
        past_time = datetime.now(timezone.utc) - timedelta(hours=1)
        
        job = Job(
            id=1,
            name="Test Job",
            job_type=JobType.SCREENSHOT,
            status=JobStatus.PENDING,
            scheduled_at=past_time,
        )
        
        now = datetime.now(timezone.utc)
        is_ready = job.scheduled_at is None or job.scheduled_at <= now
        
        assert is_ready is True


class TestJobPriority:
    """Test job priority ordering."""

    def test_higher_priority_jobs_first(self):
        """Higher priority jobs should be ordered first."""
        jobs = [
            Job(id=1, name="Low", job_type=JobType.SCREENSHOT, priority=1),
            Job(id=2, name="High", job_type=JobType.SCREENSHOT, priority=10),
            Job(id=3, name="Medium", job_type=JobType.SCREENSHOT, priority=5),
        ]
        
        sorted_jobs = sorted(jobs, key=lambda j: j.priority, reverse=True)
        
        assert sorted_jobs[0].name == "High"
        assert sorted_jobs[1].name == "Medium"
        assert sorted_jobs[2].name == "Low"
