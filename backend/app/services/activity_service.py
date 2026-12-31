"""Activity logging service for audit trail."""

import logging
from datetime import datetime, timezone, timedelta
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import ActivityLog

logger = logging.getLogger(__name__)


class ActivityService:
    """Service for logging and querying activity events."""

    def __init__(self, db: AsyncSession):
        """Initialize with database session."""
        self.db = db

    async def log_activity(
        self,
        action: str,
        entity_type: str,
        description: str,
        entity_id: Optional[int] = None,
        entity_name: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> ActivityLog:
        """Log an activity event.
        
        Args:
            action: Action performed (e.g., 'device_connected', 'job_started').
            entity_type: Type of entity ('device', 'job', 'group').
            description: Human-readable description.
            entity_id: Optional entity ID.
            entity_name: Optional entity name.
            metadata: Optional additional data.
            
        Returns:
            Created activity log entry.
        """
        activity = ActivityLog(
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            entity_name=entity_name,
            description=description,
            metadata=metadata,
        )
        self.db.add(activity)
        await self.db.commit()
        
        logger.info(f"Activity: {action} - {description}")
        return activity

    async def get_recent_activities(
        self,
        limit: int = 50,
        entity_type: Optional[str] = None,
        action: Optional[str] = None,
    ) -> list[ActivityLog]:
        """Get recent activity log entries.
        
        Args:
            limit: Maximum number of entries to return.
            entity_type: Optional filter by entity type.
            action: Optional filter by action.
            
        Returns:
            List of activity log entries.
        """
        query = select(ActivityLog)
        
        if entity_type:
            query = query.where(ActivityLog.entity_type == entity_type)
        if action:
            query = query.where(ActivityLog.action == action)
        
        query = query.order_by(ActivityLog.created_at.desc()).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_activities_by_entity(
        self,
        entity_type: str,
        entity_id: int,
        limit: int = 100,
    ) -> list[ActivityLog]:
        """Get activities for a specific entity.
        
        Args:
            entity_type: Entity type to filter by.
            entity_id: Entity ID to filter by.
            limit: Maximum entries to return.
            
        Returns:
            List of activity entries for the entity.
        """
        result = await self.db.execute(
            select(ActivityLog)
            .where(
                ActivityLog.entity_type == entity_type,
                ActivityLog.entity_id == entity_id,
            )
            .order_by(ActivityLog.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_activity_counts(
        self,
        hours: int = 24,
    ) -> dict[str, int]:
        """Get activity counts by action for the last N hours.
        
        Args:
            hours: Number of hours to look back.
            
        Returns:
            Dictionary mapping action names to counts.
        """
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        
        result = await self.db.execute(
            select(
                ActivityLog.action,
                func.count(ActivityLog.id).label("count"),
            )
            .where(ActivityLog.created_at >= cutoff)
            .group_by(ActivityLog.action)
        )
        
        return {row.action: row.count for row in result.all()}

    async def get_hourly_activity(
        self,
        hours: int = 24,
    ) -> list[dict]:
        """Get hourly activity counts.
        
        Args:
            hours: Number of hours to look back.
            
        Returns:
            List of hourly activity data.
        """
        cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
        
        result = await self.db.execute(
            select(
                func.date_trunc("hour", ActivityLog.created_at).label("hour"),
                func.count(ActivityLog.id).label("count"),
            )
            .where(ActivityLog.created_at >= cutoff)
            .group_by(func.date_trunc("hour", ActivityLog.created_at))
            .order_by(func.date_trunc("hour", ActivityLog.created_at))
        )
        
        return [
            {"hour": row.hour.isoformat(), "count": row.count}
            for row in result.all()
        ]

    async def cleanup_old_activities(self, days: int = 30) -> int:
        """Delete activity logs older than N days.
        
        Args:
            days: Number of days to retain.
            
        Returns:
            Number of deleted entries.
        """
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        
        result = await self.db.execute(
            ActivityLog.__table__.delete().where(ActivityLog.created_at < cutoff)
        )
        await self.db.commit()
        
        return result.rowcount
