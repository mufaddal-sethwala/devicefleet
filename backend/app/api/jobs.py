"""Job management API endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.job import JobStatus
from app.schemas.job import (
    JobCreate,
    JobLogResponse,
    JobResponse,
    JobStepResponse,
    JobUpdate,
)
from app.services.job_service import JobService
from app.services.activity_service import ActivityService
from app.services.llm_service import LLMService

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _job_to_response(job) -> JobResponse:
    """Convert job model to response schema."""
    return JobResponse(
        id=job.id,
        name=job.name,
        description=job.description,
        job_type=job.job_type,
        status=job.status,
        config=job.config,
        device_id=job.device_id,
        group_id=job.group_id,
        scheduled_at=job.scheduled_at,
        started_at=job.started_at,
        completed_at=job.completed_at,
        priority=job.priority,
        max_retries=job.max_retries,
        retry_count=job.retry_count,
        retry_delay_seconds=job.retry_delay_seconds,
        timeout_seconds=job.timeout_seconds,
        result=job.result,
        error_message=job.error_message,
        llm_summary=job.llm_summary,
        progress=job.progress,
        current_step=job.current_step,
        total_steps=job.total_steps,
        duration_seconds=job.duration_seconds,
        is_resumable=job.is_resumable,
        steps=[
            JobStepResponse(
                id=s.id,
                name=s.name,
                step_type=s.step_type,
                order=s.order,
                config=s.config,
                status=s.status,
                started_at=s.started_at,
                completed_at=s.completed_at,
                result=s.result,
                error_message=s.error_message,
            )
            for s in sorted(job.steps, key=lambda x: x.order)
        ],
        created_at=job.created_at,
        updated_at=job.updated_at,
    )


@router.get("", response_model=list[JobResponse])
async def list_jobs(
    status: Optional[JobStatus] = None,
    device_id: Optional[int] = None,
    limit: int = 100,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List all jobs with optional filtering."""
    service = JobService(db)
    jobs = await service.get_all_jobs(
        status=status,
        device_id=device_id,
        limit=limit,
        offset=offset,
    )
    return [_job_to_response(j) for j in jobs]


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific job by ID."""
    service = JobService(db)
    job = await service.get_job(job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    
    return _job_to_response(job)


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    data: JobCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new job."""
    service = JobService(db)
    activity_service = ActivityService(db)
    
    job = await service.create_job(data)
    
    await activity_service.log_activity(
        action="job_created",
        entity_type="job",
        entity_id=job.id,
        entity_name=job.name,
        description=f"Job '{job.name}' created ({job.job_type.value})",
        metadata={"device_id": job.device_id, "group_id": job.group_id},
    )
    
    return _job_to_response(job)


@router.patch("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: int,
    data: JobUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a job."""
    service = JobService(db)
    job = await service.update_job(job_id, data)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    
    return _job_to_response(job)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(job_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a job."""
    service = JobService(db)
    
    if not await service.delete_job(job_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )


@router.post("/{job_id}/cancel", response_model=JobResponse)
async def cancel_job(job_id: int, db: AsyncSession = Depends(get_db)):
    """Cancel a pending or running job."""
    service = JobService(db)
    activity_service = ActivityService(db)
    
    job = await service.cancel_job(job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    
    await activity_service.log_activity(
        action="job_cancelled",
        entity_type="job",
        entity_id=job.id,
        entity_name=job.name,
        description=f"Job '{job.name}' cancelled",
    )
    
    return _job_to_response(job)


@router.post("/{job_id}/retry", response_model=JobResponse)
async def retry_job(job_id: int, db: AsyncSession = Depends(get_db)):
    """Retry a failed job."""
    service = JobService(db)
    activity_service = ActivityService(db)
    
    job = await service.retry_job(job_id)
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job {job_id} cannot be retried (not found or max retries reached)",
        )
    
    await activity_service.log_activity(
        action="job_retried",
        entity_type="job",
        entity_id=job.id,
        entity_name=job.name,
        description=f"Job '{job.name}' retry #{job.retry_count}",
    )
    
    return _job_to_response(job)


@router.post("/{job_id}/run", response_model=JobResponse)
async def run_job_now(job_id: int, db: AsyncSession = Depends(get_db)):
    """Execute a job immediately."""
    service = JobService(db)
    activity_service = ActivityService(db)
    
    job = await service.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    
    if job.status not in [JobStatus.PENDING, JobStatus.QUEUED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job is not pending or queued (current status: {job.status.value})",
        )
    
    await activity_service.log_activity(
        action="job_started",
        entity_type="job",
        entity_id=job.id,
        entity_name=job.name,
        description=f"Job '{job.name}' started manually",
    )
    
    job = await service.execute_job(job_id)
    return _job_to_response(job)


@router.get("/{job_id}/logs", response_model=list[JobLogResponse])
async def get_job_logs(job_id: int, db: AsyncSession = Depends(get_db)):
    """Get logs for a specific job."""
    service = JobService(db)
    
    job = await service.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    
    logs = await service.get_job_logs(job_id)
    return [
        JobLogResponse(
            id=log.id,
            job_id=log.job_id,
            level=log.level,
            message=log.message,
            step_id=log.step_id,
            metadata=log.metadata,
            created_at=log.created_at,
        )
        for log in logs
    ]


@router.get("/{job_id}/summary")
async def get_job_summary(job_id: int, db: AsyncSession = Depends(get_db)):
    """Get LLM-generated summary for a job."""
    service = JobService(db)
    llm_service = LLMService()
    
    job = await service.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found",
        )
    
    # Build log text
    logs = await service.get_job_logs(job_id)
    log_text = "\n".join([f"[{log.level}] {log.message}" for log in logs])
    
    # Generate summary
    if job.status == JobStatus.FAILED:
        summary = await llm_service.generate_job_report(
            job_name=job.name,
            status=job.status.value,
            duration_seconds=job.duration_seconds or 0,
            logs=log_text,
            error_message=job.error_message,
        )
    else:
        summary = await llm_service.summarize_job_logs(log_text)
    
    # Update job with summary
    job.llm_summary = summary
    await db.commit()
    
    return {"job_id": job_id, "summary": summary}


@router.get("/stats/summary")
async def get_job_stats(db: AsyncSession = Depends(get_db)):
    """Get job statistics."""
    service = JobService(db)
    return await service.get_job_stats()
