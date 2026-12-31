"""Base adapter interface for device interactions."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class DeviceInfo:
    """Device information data class."""

    serial: str
    name: str
    model: Optional[str] = None
    manufacturer: Optional[str] = None
    android_version: Optional[str] = None
    sdk_version: Optional[int] = None
    screen_resolution: Optional[str] = None
    is_online: bool = False
    ip_address: Optional[str] = None
    adb_port: Optional[int] = None


@dataclass
class HealthMetrics:
    """Device health metrics data class."""

    battery_level: Optional[int] = None
    storage_total_gb: Optional[float] = None
    storage_free_gb: Optional[float] = None
    cpu_usage: Optional[float] = None
    memory_usage: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class ScreenCapture:
    """Screen capture result data class."""

    data: bytes
    width: int
    height: int
    format: str = "png"
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class CommandResult:
    """Command execution result data class."""

    success: bool
    stdout: str = ""
    stderr: str = ""
    exit_code: int = 0
    duration_ms: float = 0


class DeviceAdapter(ABC):
    """Abstract base class for device adapters.
    
    This interface defines all operations that can be performed on a device,
    whether it's a real Android device connected via ADB, an emulator, or
    a simulated device for testing.
    """

    @abstractmethod
    async def connect(self, serial: str) -> bool:
        """Connect to a device by serial number.
        
        Args:
            serial: Device serial number or connection string.
            
        Returns:
            True if connection successful, False otherwise.
        """
        pass

    @abstractmethod
    async def disconnect(self, serial: str) -> bool:
        """Disconnect from a device.
        
        Args:
            serial: Device serial number.
            
        Returns:
            True if disconnection successful.
        """
        pass

    @abstractmethod
    async def discover_devices(self) -> list[DeviceInfo]:
        """Discover all available devices.
        
        Returns:
            List of discovered devices with their basic info.
        """
        pass

    @abstractmethod
    async def get_device_info(self, serial: str) -> Optional[DeviceInfo]:
        """Get detailed information about a specific device.
        
        Args:
            serial: Device serial number.
            
        Returns:
            Device information or None if device not found.
        """
        pass

    @abstractmethod
    async def get_health_metrics(self, serial: str) -> Optional[HealthMetrics]:
        """Get health metrics for a device.
        
        Args:
            serial: Device serial number.
            
        Returns:
            Health metrics or None if unavailable.
        """
        pass

    @abstractmethod
    async def capture_screenshot(self, serial: str) -> Optional[ScreenCapture]:
        """Capture a screenshot from the device.
        
        Args:
            serial: Device serial number.
            
        Returns:
            Screenshot data or None if capture failed.
        """
        pass

    @abstractmethod
    async def install_apk(self, serial: str, apk_path: str) -> CommandResult:
        """Install an APK on the device.
        
        Args:
            serial: Device serial number.
            apk_path: Path to the APK file.
            
        Returns:
            Command execution result.
        """
        pass

    @abstractmethod
    async def uninstall_app(self, serial: str, package_name: str) -> CommandResult:
        """Uninstall an app from the device.
        
        Args:
            serial: Device serial number.
            package_name: Package name to uninstall.
            
        Returns:
            Command execution result.
        """
        pass

    @abstractmethod
    async def run_shell_command(self, serial: str, command: str) -> CommandResult:
        """Run a shell command on the device.
        
        Args:
            serial: Device serial number.
            command: Shell command to execute.
            
        Returns:
            Command execution result.
        """
        pass

    @abstractmethod
    async def capture_logcat(
        self,
        serial: str,
        lines: int = 1000,
        filter_spec: Optional[str] = None,
    ) -> CommandResult:
        """Capture logcat output from the device.
        
        Args:
            serial: Device serial number.
            lines: Number of lines to capture.
            filter_spec: Optional logcat filter specification.
            
        Returns:
            Command result with logcat output.
        """
        pass

    @abstractmethod
    async def reboot(self, serial: str, mode: str = "normal") -> CommandResult:
        """Reboot the device.
        
        Args:
            serial: Device serial number.
            mode: Reboot mode ('normal', 'recovery', 'bootloader').
            
        Returns:
            Command execution result.
        """
        pass

    @abstractmethod
    async def is_online(self, serial: str) -> bool:
        """Check if device is online and responsive.
        
        Args:
            serial: Device serial number.
            
        Returns:
            True if device is online.
        """
        pass


class EmulatorAdapter(DeviceAdapter):
    """Extended adapter interface for emulator-specific operations."""

    @abstractmethod
    async def start_emulator(self, avd_name: str, **options) -> Optional[str]:
        """Start an emulator instance.
        
        Args:
            avd_name: Android Virtual Device name.
            **options: Additional emulator options.
            
        Returns:
            Emulator serial number or None if failed.
        """
        pass

    @abstractmethod
    async def stop_emulator(self, serial: str) -> bool:
        """Stop an emulator instance.
        
        Args:
            serial: Emulator serial number.
            
        Returns:
            True if stopped successfully.
        """
        pass

    @abstractmethod
    async def list_avds(self) -> list[str]:
        """List available AVDs.
        
        Returns:
            List of AVD names.
        """
        pass
