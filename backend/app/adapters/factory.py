"""Factory for creating device adapters."""

from functools import lru_cache

from app.adapters.adb import ADBDeviceAdapter
from app.adapters.base import DeviceAdapter
from app.adapters.simulated import SimulatedDeviceAdapter
from app.config import get_settings


@lru_cache
def get_device_adapter() -> DeviceAdapter:
    """Get the appropriate device adapter based on configuration.
    
    Returns:
        SimulatedDeviceAdapter in simulated mode, ADBDeviceAdapter otherwise.
    """
    settings = get_settings()
    
    if settings.device_mode == "simulated":
        return SimulatedDeviceAdapter(device_count=settings.simulated_device_count)
    else:
        return ADBDeviceAdapter()


def clear_adapter_cache() -> None:
    """Clear the adapter cache (useful for testing)."""
    get_device_adapter.cache_clear()
