"""Device management service."""

import logging
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.adapters import get_device_adapter
from app.models.device import Device, DeviceGroup, DeviceGroupAssociation, DeviceStatus, DeviceType
from app.schemas.device import DeviceCreate, DeviceUpdate, DeviceGroupCreate, DeviceGroupUpdate

logger = logging.getLogger(__name__)


class DeviceService:
    """Service for managing devices and device groups."""

    def __init__(self, db: AsyncSession):
        """Initialize with database session."""
        self.db = db
        self.adapter = get_device_adapter()

    async def discover_and_sync_devices(self) -> list[Device]:
        """Discover devices via adapter and sync with database.
        
        Returns:
            List of all devices after sync.
        """
        discovered = await self.adapter.discover_devices()
        
        for info in discovered:
            # Check if device exists
            result = await self.db.execute(
                select(Device).where(Device.serial == info.serial)
            )
            device = result.scalar_one_or_none()
            
            if device:
                # Update existing device
                device.name = info.name
                device.model = info.model
                device.manufacturer = info.manufacturer
                device.android_version = info.android_version
                device.sdk_version = info.sdk_version
                device.screen_resolution = info.screen_resolution
                device.status = DeviceStatus.ONLINE if info.is_online else DeviceStatus.OFFLINE
                device.ip_address = info.ip_address
                device.adb_port = info.adb_port
                device.last_heartbeat = datetime.now(timezone.utc)
            else:
                # Create new device
                device_type = DeviceType.SIMULATED
                if "emulator" in info.serial.lower():
                    device_type = DeviceType.EMULATOR
                elif not info.serial.startswith("sim-"):
                    device_type = DeviceType.PHYSICAL
                
                device = Device(
                    serial=info.serial,
                    name=info.name,
                    device_type=device_type,
                    status=DeviceStatus.ONLINE if info.is_online else DeviceStatus.OFFLINE,
                    model=info.model,
                    manufacturer=info.manufacturer,
                    android_version=info.android_version,
                    sdk_version=info.sdk_version,
                    screen_resolution=info.screen_resolution,
                    ip_address=info.ip_address,
                    adb_port=info.adb_port,
                    last_heartbeat=datetime.now(timezone.utc),
                )
                self.db.add(device)
        
        await self.db.commit()
        return await self.get_all_devices()

    async def get_all_devices(self, active_only: bool = True) -> list[Device]:
        """Get all devices from the database."""
        query = select(Device).options(selectinload(Device.group_associations))
        if active_only:
            query = query.where(Device.is_active == True)
        query = query.order_by(Device.name)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_device(self, device_id: int) -> Optional[Device]:
        """Get a device by ID."""
        result = await self.db.execute(
            select(Device)
            .options(selectinload(Device.group_associations))
            .where(Device.id == device_id)
        )
        return result.scalar_one_or_none()

    async def get_device_by_serial(self, serial: str) -> Optional[Device]:
        """Get a device by serial number."""
        result = await self.db.execute(
            select(Device)
            .options(selectinload(Device.group_associations))
            .where(Device.serial == serial)
        )
        return result.scalar_one_or_none()

    async def create_device(self, data: DeviceCreate) -> Device:
        """Create a new device."""
        device = Device(
            serial=data.serial,
            name=data.name,
            device_type=data.device_type,
            model=data.model,
            manufacturer=data.manufacturer,
            android_version=data.android_version,
            sdk_version=data.sdk_version,
            screen_resolution=data.screen_resolution,
            ip_address=data.ip_address,
            adb_port=data.adb_port,
            avd_name=data.avd_name,
            tags=data.tags,
            notes=data.notes,
        )
        self.db.add(device)
        await self.db.commit()
        await self.db.refresh(device)
        return device

    async def update_device(self, device_id: int, data: DeviceUpdate) -> Optional[Device]:
        """Update a device."""
        device = await self.get_device(device_id)
        if not device:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(device, field, value)
        
        await self.db.commit()
        await self.db.refresh(device)
        return device

    async def delete_device(self, device_id: int) -> bool:
        """Delete a device (soft delete by setting is_active=False)."""
        device = await self.get_device(device_id)
        if not device:
            return False
        
        device.is_active = False
        await self.db.commit()
        return True

    async def update_health_metrics(self, device_id: int) -> Optional[Device]:
        """Update health metrics for a device via the adapter."""
        device = await self.get_device(device_id)
        if not device:
            return None
        
        metrics = await self.adapter.get_health_metrics(device.serial)
        if metrics:
            device.battery_level = metrics.battery_level
            device.storage_total_gb = metrics.storage_total_gb
            device.storage_free_gb = metrics.storage_free_gb
            device.cpu_usage = metrics.cpu_usage
            device.memory_usage = metrics.memory_usage
            device.last_heartbeat = datetime.now(timezone.utc)
            device.status = DeviceStatus.ONLINE
        else:
            device.status = DeviceStatus.OFFLINE
        
        await self.db.commit()
        await self.db.refresh(device)
        return device

    async def perform_heartbeat(self, device_id: int) -> bool:
        """Perform a heartbeat check on a device."""
        device = await self.get_device(device_id)
        if not device:
            return False
        
        is_online = await self.adapter.is_online(device.serial)
        device.status = DeviceStatus.ONLINE if is_online else DeviceStatus.OFFLINE
        device.last_heartbeat = datetime.now(timezone.utc)
        
        if is_online:
            await self.update_health_metrics(device_id)
        
        await self.db.commit()
        return is_online

    async def capture_screenshot(self, device_id: int) -> Optional[bytes]:
        """Capture a screenshot from a device."""
        device = await self.get_device(device_id)
        if not device:
            return None
        
        capture = await self.adapter.capture_screenshot(device.serial)
        return capture.data if capture else None

    # Device Group methods

    async def get_all_groups(self) -> list[DeviceGroup]:
        """Get all device groups."""
        result = await self.db.execute(
            select(DeviceGroup)
            .options(selectinload(DeviceGroup.device_associations))
            .order_by(DeviceGroup.name)
        )
        return list(result.scalars().all())

    async def get_group(self, group_id: int) -> Optional[DeviceGroup]:
        """Get a device group by ID."""
        result = await self.db.execute(
            select(DeviceGroup)
            .options(selectinload(DeviceGroup.device_associations))
            .where(DeviceGroup.id == group_id)
        )
        return result.scalar_one_or_none()

    async def create_group(self, data: DeviceGroupCreate) -> DeviceGroup:
        """Create a new device group."""
        group = DeviceGroup(
            name=data.name,
            description=data.description,
            color=data.color,
            icon=data.icon,
        )
        self.db.add(group)
        await self.db.flush()
        
        # Add devices to group
        for device_id in data.device_ids:
            assoc = DeviceGroupAssociation(device_id=device_id, group_id=group.id)
            self.db.add(assoc)
        
        await self.db.commit()
        await self.db.refresh(group)
        return group

    async def update_group(self, group_id: int, data: DeviceGroupUpdate) -> Optional[DeviceGroup]:
        """Update a device group."""
        group = await self.get_group(group_id)
        if not group:
            return None
        
        update_data = data.model_dump(exclude_unset=True, exclude={"device_ids"})
        for field, value in update_data.items():
            setattr(group, field, value)
        
        # Update device associations if provided
        if data.device_ids is not None:
            # Remove existing associations
            await self.db.execute(
                DeviceGroupAssociation.__table__.delete().where(
                    DeviceGroupAssociation.group_id == group_id
                )
            )
            # Add new associations
            for device_id in data.device_ids:
                assoc = DeviceGroupAssociation(device_id=device_id, group_id=group_id)
                self.db.add(assoc)
        
        await self.db.commit()
        await self.db.refresh(group)
        return group

    async def delete_group(self, group_id: int) -> bool:
        """Delete a device group."""
        group = await self.get_group(group_id)
        if not group:
            return False
        
        await self.db.delete(group)
        await self.db.commit()
        return True

    async def get_devices_in_group(self, group_id: int) -> list[Device]:
        """Get all devices in a group."""
        result = await self.db.execute(
            select(Device)
            .join(DeviceGroupAssociation)
            .where(DeviceGroupAssociation.group_id == group_id)
            .options(selectinload(Device.group_associations))
        )
        return list(result.scalars().all())

    async def get_device_stats(self) -> dict:
        """Get device statistics."""
        result = await self.db.execute(
            select(
                func.count(Device.id).label("total"),
                func.count(Device.id).filter(Device.status == DeviceStatus.ONLINE).label("online"),
                func.count(Device.id).filter(Device.status == DeviceStatus.OFFLINE).label("offline"),
                func.count(Device.id).filter(Device.status == DeviceStatus.BUSY).label("busy"),
                func.count(Device.id).filter(Device.status == DeviceStatus.ERROR).label("error"),
                func.count(Device.id).filter(Device.device_type == DeviceType.PHYSICAL).label("physical"),
                func.count(Device.id).filter(Device.device_type == DeviceType.EMULATOR).label("emulator"),
                func.count(Device.id).filter(Device.device_type == DeviceType.SIMULATED).label("simulated"),
                func.avg(Device.battery_level).label("avg_battery"),
            ).where(Device.is_active == True)
        )
        row = result.one()
        
        return {
            "total_devices": row.total,
            "online_devices": row.online,
            "offline_devices": row.offline,
            "busy_devices": row.busy,
            "error_devices": row.error,
            "physical_devices": row.physical,
            "emulators": row.emulator,
            "simulated_devices": row.simulated,
            "avg_battery_level": float(row.avg_battery) if row.avg_battery else None,
        }
