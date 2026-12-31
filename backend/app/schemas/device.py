"""Pydantic schemas for Device and DeviceGroup."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.device import DeviceStatus, DeviceType


class DeviceHealthMetrics(BaseModel):
    """Device health metrics snapshot."""

    battery_level: Optional[int] = Field(None, ge=0, le=100)
    storage_total_gb: Optional[float] = Field(None, ge=0)
    storage_free_gb: Optional[float] = Field(None, ge=0)
    storage_used_percent: Optional[float] = Field(None, ge=0, le=100)
    cpu_usage: Optional[float] = Field(None, ge=0, le=100)
    memory_usage: Optional[float] = Field(None, ge=0, le=100)


class DeviceBase(BaseModel):
    """Base device schema."""

    name: str = Field(..., min_length=1, max_length=200)
    device_type: DeviceType = DeviceType.PHYSICAL
    model: Optional[str] = Field(None, max_length=200)
    manufacturer: Optional[str] = Field(None, max_length=200)
    android_version: Optional[str] = Field(None, max_length=50)
    sdk_version: Optional[int] = Field(None, ge=1, le=50)
    screen_resolution: Optional[str] = Field(None, max_length=50)
    ip_address: Optional[str] = Field(None, max_length=50)
    adb_port: Optional[int] = Field(None, ge=1, le=65535)
    avd_name: Optional[str] = Field(None, max_length=200)
    tags: Optional[str] = None
    notes: Optional[str] = None


class DeviceCreate(DeviceBase):
    """Schema for creating a device."""

    serial: str = Field(..., min_length=1, max_length=100)


class DeviceUpdate(BaseModel):
    """Schema for updating a device."""

    name: Optional[str] = Field(None, min_length=1, max_length=200)
    status: Optional[DeviceStatus] = None
    model: Optional[str] = Field(None, max_length=200)
    manufacturer: Optional[str] = Field(None, max_length=200)
    android_version: Optional[str] = Field(None, max_length=50)
    sdk_version: Optional[int] = Field(None, ge=1, le=50)
    screen_resolution: Optional[str] = Field(None, max_length=50)
    battery_level: Optional[int] = Field(None, ge=0, le=100)
    storage_total_gb: Optional[float] = Field(None, ge=0)
    storage_free_gb: Optional[float] = Field(None, ge=0)
    cpu_usage: Optional[float] = Field(None, ge=0, le=100)
    memory_usage: Optional[float] = Field(None, ge=0, le=100)
    ip_address: Optional[str] = Field(None, max_length=50)
    adb_port: Optional[int] = Field(None, ge=1, le=65535)
    tags: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class DeviceResponse(DeviceBase):
    """Schema for device response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    serial: str
    status: DeviceStatus
    battery_level: Optional[int] = None
    storage_total_gb: Optional[float] = None
    storage_free_gb: Optional[float] = None
    storage_used_percent: Optional[float] = None
    cpu_usage: Optional[float] = None
    memory_usage: Optional[float] = None
    last_heartbeat: Optional[datetime] = None
    emulator_pid: Optional[int] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    group_ids: list[int] = Field(default_factory=list)


class DeviceGroupBase(BaseModel):
    """Base device group schema."""

    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    color: str = Field(default="#6366f1", max_length=20)
    icon: str = Field(default="folder", max_length=50)


class DeviceGroupCreate(DeviceGroupBase):
    """Schema for creating a device group."""

    device_ids: list[int] = Field(default_factory=list)


class DeviceGroupUpdate(BaseModel):
    """Schema for updating a device group."""

    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    color: Optional[str] = Field(None, max_length=20)
    icon: Optional[str] = Field(None, max_length=50)
    device_ids: Optional[list[int]] = None


class DeviceGroupResponse(DeviceGroupBase):
    """Schema for device group response."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    device_count: int
    device_ids: list[int] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
