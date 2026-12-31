"""Device group management API endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.device import (
    DeviceGroupCreate,
    DeviceGroupResponse,
    DeviceGroupUpdate,
    DeviceResponse,
)
from app.services.device_service import DeviceService
from app.services.activity_service import ActivityService

router = APIRouter(prefix="/groups", tags=["groups"])


def _group_to_response(group) -> DeviceGroupResponse:
    """Convert group model to response schema."""
    return DeviceGroupResponse(
        id=group.id,
        name=group.name,
        description=group.description,
        color=group.color,
        icon=group.icon,
        device_count=group.device_count,
        device_ids=[assoc.device_id for assoc in group.device_associations],
        created_at=group.created_at,
        updated_at=group.updated_at,
    )


@router.get("", response_model=list[DeviceGroupResponse])
async def list_groups(db: AsyncSession = Depends(get_db)):
    """List all device groups."""
    service = DeviceService(db)
    groups = await service.get_all_groups()
    return [_group_to_response(g) for g in groups]


@router.get("/{group_id}", response_model=DeviceGroupResponse)
async def get_group(group_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific device group by ID."""
    service = DeviceService(db)
    group = await service.get_group(group_id)
    
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group {group_id} not found",
        )
    
    return _group_to_response(group)


@router.post("", response_model=DeviceGroupResponse, status_code=status.HTTP_201_CREATED)
async def create_group(
    data: DeviceGroupCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new device group."""
    service = DeviceService(db)
    activity_service = ActivityService(db)
    
    group = await service.create_group(data)
    
    await activity_service.log_activity(
        action="group_created",
        entity_type="group",
        entity_id=group.id,
        entity_name=group.name,
        description=f"Group '{group.name}' created with {len(data.device_ids)} devices",
    )
    
    return _group_to_response(group)


@router.patch("/{group_id}", response_model=DeviceGroupResponse)
async def update_group(
    group_id: int,
    data: DeviceGroupUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a device group."""
    service = DeviceService(db)
    group = await service.update_group(group_id, data)
    
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group {group_id} not found",
        )
    
    return _group_to_response(group)


@router.delete("/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_group(group_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a device group."""
    service = DeviceService(db)
    activity_service = ActivityService(db)
    
    group = await service.get_group(group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group {group_id} not found",
        )
    
    await service.delete_group(group_id)
    
    await activity_service.log_activity(
        action="group_deleted",
        entity_type="group",
        entity_id=group_id,
        entity_name=group.name,
        description=f"Group '{group.name}' deleted",
    )


@router.get("/{group_id}/devices", response_model=list[DeviceResponse])
async def get_group_devices(group_id: int, db: AsyncSession = Depends(get_db)):
    """Get all devices in a group."""
    service = DeviceService(db)
    
    group = await service.get_group(group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group {group_id} not found",
        )
    
    devices = await service.get_devices_in_group(group_id)
    
    # Import the response converter from devices module
    from app.api.devices import _device_to_response
    return [_device_to_response(d) for d in devices]


@router.post("/{group_id}/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def add_device_to_group(
    group_id: int,
    device_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Add a device to a group."""
    service = DeviceService(db)
    
    group = await service.get_group(group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group {group_id} not found",
        )
    
    device = await service.get_device(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device {device_id} not found",
        )
    
    # Get current device IDs and add the new one
    current_ids = [assoc.device_id for assoc in group.device_associations]
    if device_id not in current_ids:
        current_ids.append(device_id)
        await service.update_group(group_id, DeviceGroupUpdate(device_ids=current_ids))


@router.delete("/{group_id}/devices/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_device_from_group(
    group_id: int,
    device_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Remove a device from a group."""
    service = DeviceService(db)
    
    group = await service.get_group(group_id)
    if not group:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Group {group_id} not found",
        )
    
    # Get current device IDs and remove the specified one
    current_ids = [assoc.device_id for assoc in group.device_associations]
    if device_id in current_ids:
        current_ids.remove(device_id)
        await service.update_group(group_id, DeviceGroupUpdate(device_ids=current_ids))
