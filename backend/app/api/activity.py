"""Activity log API endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.activity import ActivityLogResponse
from app.services.activity_service import ActivityService

router = APIRouter(prefix="/activity", tags=["activity"])


@router.get("", response_model=list[ActivityLogResponse])
async def get_activities(
    limit: int = 50,
    entity_type: Optional[str] = None,
    action: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    """Get recent activity log entries."""
    service = ActivityService(db)
    activities = await service.get_recent_activities(
        limit=limit,
        entity_type=entity_type,
        action=action,
    )
    return [
        ActivityLogResponse(
            id=a.id,
            action=a.action,
            entity_type=a.entity_type,
            entity_id=a.entity_id,
            entity_name=a.entity_name,
            description=a.description,
            metadata=a.metadata,
            created_at=a.created_at,
        )
        for a in activities
    ]


@router.get("/{entity_type}/{entity_id}", response_model=list[ActivityLogResponse])
async def get_entity_activities(
    entity_type: str,
    entity_id: int,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """Get activities for a specific entity."""
    service = ActivityService(db)
    activities = await service.get_activities_by_entity(
        entity_type=entity_type,
        entity_id=entity_id,
        limit=limit,
    )
    return [
        ActivityLogResponse(
            id=a.id,
            action=a.action,
            entity_type=a.entity_type,
            entity_id=a.entity_id,
            entity_name=a.entity_name,
            description=a.description,
            metadata=a.metadata,
            created_at=a.created_at,
        )
        for a in activities
    ]
