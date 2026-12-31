"""Pydantic schemas for ActivityLog."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict


class ActivityLogResponse(BaseModel):
    """Schema for activity log response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    action: str
    entity_type: str
    entity_id: Optional[int] = None
    entity_name: Optional[str] = None
    description: str
    metadata: Optional[dict[str, Any]] = None
    created_at: datetime
