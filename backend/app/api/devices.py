"""Device management API endpoints."""

import base64
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.device import (
    DeviceCreate,
    DeviceResponse,
    DeviceUpdate,
)
from app.services.device_service import DeviceService
from app.services.activity_service import ActivityService

router = APIRouter(prefix="/devices", tags=["devices"])


def _device_to_response(device) -> DeviceResponse:
    """Convert device model to response schema."""
    return DeviceResponse(
        id=device.id,
        serial=device.serial,
        name=device.name,
        device_type=device.device_type,
        status=device.status,
        model=device.model,
        manufacturer=device.manufacturer,
        android_version=device.android_version,
        sdk_version=device.sdk_version,
        screen_resolution=device.screen_resolution,
        battery_level=device.battery_level,
        storage_total_gb=device.storage_total_gb,
        storage_free_gb=device.storage_free_gb,
        storage_used_percent=device.storage_used_percent,
        cpu_usage=device.cpu_usage,
        memory_usage=device.memory_usage,
        ip_address=device.ip_address,
        adb_port=device.adb_port,
        avd_name=device.avd_name,
        last_heartbeat=device.last_heartbeat,
        emulator_pid=device.emulator_pid,
        tags=device.tags,
        notes=device.notes,
        is_active=device.is_active,
        created_at=device.created_at,
        updated_at=device.updated_at,
        group_ids=[assoc.group_id for assoc in device.group_associations],
    )


@router.get("", response_model=list[DeviceResponse])
async def list_devices(
    active_only: bool = True,
    db: AsyncSession = Depends(get_db),
):
    """List all devices in the fleet."""
    service = DeviceService(db)
    devices = await service.get_all_devices(active_only=active_only)
    return [_device_to_response(d) for d in devices]


@router.get("/discover", response_model=list[DeviceResponse])
async def discover_devices(db: AsyncSession = Depends(get_db)):
    """Discover devices via ADB and sync with database."""
    service = DeviceService(db)
    activity_service = ActivityService(db)
    
    devices = await service.discover_and_sync_devices()
    
    await activity_service.log_activity(
        action="device_discovery",
        entity_type="device",
        description=f"Discovered {len(devices)} devices",
    )
    
    return [_device_to_response(d) for d in devices]


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(device_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific device by ID."""
    service = DeviceService(db)
    device = await service.get_device(device_id)
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device {device_id} not found",
        )
    
    return _device_to_response(device)


@router.post("", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def create_device(
    data: DeviceCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new device entry."""
    service = DeviceService(db)
    activity_service = ActivityService(db)
    
    # Check if device with serial already exists
    existing = await service.get_device_by_serial(data.serial)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Device with serial {data.serial} already exists",
        )
    
    device = await service.create_device(data)
    
    await activity_service.log_activity(
        action="device_created",
        entity_type="device",
        entity_id=device.id,
        entity_name=device.name,
        description=f"Device '{device.name}' ({device.serial}) created",
    )
    
    return _device_to_response(device)


@router.patch("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int,
    data: DeviceUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a device."""
    service = DeviceService(db)
    device = await service.update_device(device_id, data)
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device {device_id} not found",
        )
    
    return _device_to_response(device)


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(device_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a device (soft delete)."""
    service = DeviceService(db)
    activity_service = ActivityService(db)
    
    device = await service.get_device(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device {device_id} not found",
        )
    
    await service.delete_device(device_id)
    
    await activity_service.log_activity(
        action="device_deleted",
        entity_type="device",
        entity_id=device_id,
        entity_name=device.name,
        description=f"Device '{device.name}' deleted",
    )


@router.post("/{device_id}/heartbeat")
async def device_heartbeat(device_id: int, db: AsyncSession = Depends(get_db)):
    """Perform a heartbeat check on a device."""
    service = DeviceService(db)
    
    device = await service.get_device(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device {device_id} not found",
        )
    
    is_online = await service.perform_heartbeat(device_id)
    
    return {"device_id": device_id, "online": is_online}


@router.get("/{device_id}/health")
async def get_device_health(device_id: int, db: AsyncSession = Depends(get_db)):
    """Get current health metrics for a device."""
    service = DeviceService(db)
    device = await service.update_health_metrics(device_id)
    
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device {device_id} not found",
        )
    
    return {
        "device_id": device_id,
        "status": device.status.value,
        "battery_level": device.battery_level,
        "storage_total_gb": device.storage_total_gb,
        "storage_free_gb": device.storage_free_gb,
        "storage_used_percent": device.storage_used_percent,
        "cpu_usage": device.cpu_usage,
        "memory_usage": device.memory_usage,
        "last_heartbeat": device.last_heartbeat.isoformat() if device.last_heartbeat else None,
    }


@router.get("/{device_id}/screenshot")
async def capture_screenshot(device_id: int, db: AsyncSession = Depends(get_db)):
    """Capture a screenshot from a device."""
    service = DeviceService(db)
    
    device = await service.get_device(device_id)
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Device {device_id} not found",
        )
    
    screenshot_data = await service.capture_screenshot(device_id)
    
    if not screenshot_data:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Failed to capture screenshot - device may be offline",
        )
    
    return {
        "device_id": device_id,
        "image_base64": base64.b64encode(screenshot_data).decode(),
        "format": "png",
    }


@router.get("/stats/summary")
async def get_device_stats(db: AsyncSession = Depends(get_db)):
    """Get device fleet statistics."""
    service = DeviceService(db)
    return await service.get_device_stats()
