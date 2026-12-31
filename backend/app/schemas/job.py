"""Pydantic schemas for Job and related models."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.job import JobStatus, JobType, StepStatus


class JobStepCreate(BaseModel):
    """Schema for creating a job step."""

    name: str = Field(..., min_length=1, max_length=200)
    step_type: str = Field(..., min_length=1, max_length=100)
    order: int = Field(..., ge=0)
    config: Optional[dict[str, Any]] = None


class JobStepResponse(BaseModel):
    """Schema for job step response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    step_type: str
    order: int
    config: Optional[dict[str, Any]] = None
    status: StepStatus
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[dict[str, Any]] = None
    error_message: Optional[str] = None


class JobBase(BaseModel):
    """Base job schema."""

    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    job_type: JobType
    config: Optional[dict[str, Any]] = None
    priority: int = Field(default=5, ge=1, le=10)
    max_retries: int = Field(default=3, ge=0, le=10)
    retry_delay_seconds: int = Field(default=30, ge=0)
    timeout_seconds: int = Field(default=3600, ge=60)


class JobCreate(JobBase):
    """Schema for creating a job."""

    device_id: Optional[int] = None
    group_id: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    steps: list[JobStepCreate] = Field(default_factory=list)


class JobUpdate(BaseModel):
    """Schema for updating a job."""

    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[JobStatus] = None
    priority: Optional[int] = Field(None, ge=1, le=10)
    scheduled_at: Optional[datetime] = None


class JobLogResponse(BaseModel):
    """Schema for job log response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    level: str
    message: str
    step_id: Optional[int] = None
    metadata: Optional[dict[str, Any]] = None
    created_at: datetime


class JobResponse(JobBase):
    """Schema for job response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    status: JobStatus
    device_id: Optional[int] = None
    group_id: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int
    result: Optional[dict[str, Any]] = None
    error_message: Optional[str] = None
    llm_summary: Optional[str] = None
    progress: float
    current_step: int
    total_steps: int
    duration_seconds: Optional[float] = None
    is_resumable: bool
    steps: list[JobStepResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
