"""Device and DeviceGroup models."""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.job import Job


import enum


class DeviceStatus(str, enum.Enum):
    """Device connection status."""

    ONLINE = "online"
    OFFLINE = "offline"
    BUSY = "busy"
    ERROR = "error"


class DeviceType(str, enum.Enum):
    """Type of Android device."""

    PHYSICAL = "physical"
    EMULATOR = "emulator"
    SIMULATED = "simulated"


class Device(Base, TimestampMixin):
    """Represents an Android device or emulator in the fleet."""

    __tablename__ = "devices"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    serial: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    device_type: Mapped[DeviceType] = mapped_column(
        Enum(DeviceType), default=DeviceType.PHYSICAL, nullable=False
    )
    status: Mapped[DeviceStatus] = mapped_column(
        Enum(DeviceStatus), default=DeviceStatus.OFFLINE, nullable=False
    )

    # Device info
    model: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    manufacturer: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    android_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    sdk_version: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    screen_resolution: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Health metrics
    battery_level: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    storage_total_gb: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    storage_free_gb: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    cpu_usage: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    memory_usage: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Connection info
    ip_address: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    adb_port: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    last_heartbeat: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Emulator-specific
    avd_name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    emulator_pid: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Metadata
    tags: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    group_associations: Mapped[list["DeviceGroupAssociation"]] = relationship(
        "DeviceGroupAssociation", back_populates="device", cascade="all, delete-orphan"
    )
    jobs: Mapped[list["Job"]] = relationship("Job", back_populates="device")

    @property
    def groups(self) -> list["DeviceGroup"]:
        """Get all groups this device belongs to."""
        return [assoc.group for assoc in self.group_associations]

    @property
    def storage_used_percent(self) -> Optional[float]:
        """Calculate storage usage percentage."""
        if self.storage_total_gb and self.storage_free_gb:
            used = self.storage_total_gb - self.storage_free_gb
            return round((used / self.storage_total_gb) * 100, 1)
        return None


class DeviceGroup(Base, TimestampMixin):
    """Group of devices for batch operations."""

    __tablename__ = "device_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    color: Mapped[str] = mapped_column(String(20), default="#6366f1", nullable=False)
    icon: Mapped[str] = mapped_column(String(50), default="folder", nullable=False)

    # Relationships
    device_associations: Mapped[list["DeviceGroupAssociation"]] = relationship(
        "DeviceGroupAssociation", back_populates="group", cascade="all, delete-orphan"
    )

    @property
    def devices(self) -> list[Device]:
        """Get all devices in this group."""
        return [assoc.device for assoc in self.device_associations]

    @property
    def device_count(self) -> int:
        """Get the number of devices in this group."""
        return len(self.device_associations)


class DeviceGroupAssociation(Base):
    """Many-to-many association between devices and groups."""

    __tablename__ = "device_group_associations"

    device_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("devices.id", ondelete="CASCADE"), primary_key=True
    )
    group_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("device_groups.id", ondelete="CASCADE"), primary_key=True
    )

    # Relationships
    device: Mapped[Device] = relationship("Device", back_populates="group_associations")
    group: Mapped[DeviceGroup] = relationship("DeviceGroup", back_populates="device_associations")
