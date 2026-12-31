"""Device adapters for DeviceFleet."""

from app.adapters.base import DeviceAdapter, DeviceInfo, ScreenCapture
from app.adapters.simulated import SimulatedDeviceAdapter
from app.adapters.adb import ADBDeviceAdapter
from app.adapters.factory import get_device_adapter

__all__ = [
    "DeviceAdapter",
    "DeviceInfo",
    "ScreenCapture",
    "SimulatedDeviceAdapter",
    "ADBDeviceAdapter",
    "get_device_adapter",
]
