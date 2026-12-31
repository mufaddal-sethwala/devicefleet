"""ADB device adapter for real Android devices."""

import asyncio
import logging
import re
import subprocess
from pathlib import Path
from typing import Optional

from app.adapters.base import (
    CommandResult,
    DeviceAdapter,
    DeviceInfo,
    EmulatorAdapter,
    HealthMetrics,
    ScreenCapture,
)
from app.config import get_settings

logger = logging.getLogger(__name__)


class ADBDeviceAdapter(DeviceAdapter, EmulatorAdapter):
    """Device adapter using ADB for real Android devices and emulators.
    
    This adapter interacts with real Android devices through the Android
    Debug Bridge (ADB). It can also manage Android emulators.
    """

    def __init__(self):
        """Initialize the ADB adapter."""
        self.settings = get_settings()
        self.adb_path = self.settings.adb_path
        self.emulator_path = self.settings.emulator_path
        self._ensure_adb_server()

    def _ensure_adb_server(self) -> None:
        """Ensure ADB server is running."""
        try:
            subprocess.run(
                [self.adb_path, "start-server"],
                capture_output=True,
                timeout=10,
            )
        except (subprocess.SubprocessError, FileNotFoundError) as e:
            logger.warning(f"Could not start ADB server: {e}")

    async def _run_adb(
        self,
        args: list[str],
        serial: Optional[str] = None,
        timeout: int = 30,
    ) -> CommandResult:
        """Run an ADB command asynchronously.
        
        Args:
            args: ADB command arguments.
            serial: Optional device serial to target.
            timeout: Command timeout in seconds.
            
        Returns:
            Command execution result.
        """
        cmd = [self.adb_path]
        if serial:
            cmd.extend(["-s", serial])
        cmd.extend(args)

        try:
            start_time = asyncio.get_event_loop().time()
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout,
                )
                duration_ms = (asyncio.get_event_loop().time() - start_time) * 1000
                
                return CommandResult(
                    success=process.returncode == 0,
                    stdout=stdout.decode("utf-8", errors="replace"),
                    stderr=stderr.decode("utf-8", errors="replace"),
                    exit_code=process.returncode or 0,
                    duration_ms=duration_ms,
                )
            except asyncio.TimeoutError:
                process.kill()
                await process.wait()
                return CommandResult(
                    success=False,
                    stderr=f"Command timed out after {timeout}s",
                    exit_code=-1,
                )
        except FileNotFoundError:
            return CommandResult(
                success=False,
                stderr=f"ADB not found at {self.adb_path}",
                exit_code=-1,
            )
        except Exception as e:
            return CommandResult(
                success=False,
                stderr=str(e),
                exit_code=-1,
            )

    async def connect(self, serial: str) -> bool:
        """Connect to a device over TCP/IP."""
        if ":" in serial:  # TCP connection
            result = await self._run_adb(["connect", serial])
            return result.success and "connected" in result.stdout.lower()
        return True  # USB devices are auto-connected

    async def disconnect(self, serial: str) -> bool:
        """Disconnect from a TCP/IP device."""
        if ":" in serial:
            result = await self._run_adb(["disconnect", serial])
            return result.success
        return True

    async def discover_devices(self) -> list[DeviceInfo]:
        """Discover all devices connected via ADB."""
        result = await self._run_adb(["devices", "-l"])
        if not result.success:
            return []

        devices = []
        for line in result.stdout.strip().split("\n")[1:]:
            if not line.strip():
                continue
                
            parts = line.split()
            if len(parts) >= 2:
                serial = parts[0]
                state = parts[1]
                
                if state == "device":
                    info = await self.get_device_info(serial)
                    if info:
                        devices.append(info)

        return devices

    async def get_device_info(self, serial: str) -> Optional[DeviceInfo]:
        """Get detailed information about a device."""
        # Check if device is online
        result = await self._run_adb(["get-state"], serial=serial)
        if not result.success or "device" not in result.stdout:
            return None

        # Get device properties
        props = {}
        prop_names = [
            "ro.product.model",
            "ro.product.manufacturer",
            "ro.build.version.release",
            "ro.build.version.sdk",
        ]
        
        for prop in prop_names:
            result = await self._run_adb(["shell", "getprop", prop], serial=serial)
            if result.success:
                props[prop] = result.stdout.strip()

        # Get screen resolution
        result = await self._run_adb(["shell", "wm", "size"], serial=serial)
        resolution = None
        if result.success:
            match = re.search(r"(\d+x\d+)", result.stdout)
            if match:
                resolution = match.group(1)

        # Determine device name
        model = props.get("ro.product.model", "Unknown")
        manufacturer = props.get("ro.product.manufacturer", "Unknown")
        name = f"{manufacturer} {model}"

        return DeviceInfo(
            serial=serial,
            name=name,
            model=model,
            manufacturer=manufacturer,
            android_version=props.get("ro.build.version.release"),
            sdk_version=int(props.get("ro.build.version.sdk", 0)) or None,
            screen_resolution=resolution,
            is_online=True,
        )

    async def get_health_metrics(self, serial: str) -> Optional[HealthMetrics]:
        """Get health metrics from a device."""
        if not await self.is_online(serial):
            return None

        metrics = HealthMetrics()

        # Battery level
        result = await self._run_adb(
            ["shell", "dumpsys", "battery"],
            serial=serial,
        )
        if result.success:
            match = re.search(r"level:\s*(\d+)", result.stdout)
            if match:
                metrics.battery_level = int(match.group(1))

        # Storage info
        result = await self._run_adb(
            ["shell", "df", "/data"],
            serial=serial,
        )
        if result.success:
            lines = result.stdout.strip().split("\n")
            if len(lines) >= 2:
                parts = lines[1].split()
                if len(parts) >= 4:
                    # Values are in 1K blocks
                    total_kb = int(parts[1])
                    free_kb = int(parts[3])
                    metrics.storage_total_gb = round(total_kb / (1024 * 1024), 2)
                    metrics.storage_free_gb = round(free_kb / (1024 * 1024), 2)

        # CPU usage
        result = await self._run_adb(
            ["shell", "top", "-n", "1", "-b"],
            serial=serial,
            timeout=10,
        )
        if result.success:
            match = re.search(r"(\d+)%\s*cpu", result.stdout, re.IGNORECASE)
            if match:
                metrics.cpu_usage = float(match.group(1))

        # Memory usage
        result = await self._run_adb(
            ["shell", "cat", "/proc/meminfo"],
            serial=serial,
        )
        if result.success:
            total_match = re.search(r"MemTotal:\s*(\d+)", result.stdout)
            free_match = re.search(r"MemAvailable:\s*(\d+)", result.stdout)
            if total_match and free_match:
                total = int(total_match.group(1))
                free = int(free_match.group(1))
                metrics.memory_usage = round((total - free) / total * 100, 1)

        return metrics

    async def capture_screenshot(self, serial: str) -> Optional[ScreenCapture]:
        """Capture a screenshot from the device."""
        result = await self._run_adb(
            ["exec-out", "screencap", "-p"],
            serial=serial,
            timeout=30,
        )
        
        if not result.success:
            return None

        # The output is raw PNG data
        png_data = result.stdout.encode("latin-1")
        
        # Validate PNG signature
        if not png_data.startswith(b"\x89PNG"):
            return None

        # Parse dimensions from PNG header (IHDR chunk)
        try:
            width = int.from_bytes(png_data[16:20], "big")
            height = int.from_bytes(png_data[20:24], "big")
        except Exception:
            width = 0
            height = 0

        return ScreenCapture(
            data=png_data,
            width=width,
            height=height,
            format="png",
        )

    async def install_apk(self, serial: str, apk_path: str) -> CommandResult:
        """Install an APK on the device."""
        if not Path(apk_path).exists():
            return CommandResult(
                success=False,
                stderr=f"APK file not found: {apk_path}",
                exit_code=1,
            )
        
        return await self._run_adb(
            ["install", "-r", apk_path],
            serial=serial,
            timeout=120,
        )

    async def uninstall_app(self, serial: str, package_name: str) -> CommandResult:
        """Uninstall an app from the device."""
        return await self._run_adb(
            ["uninstall", package_name],
            serial=serial,
            timeout=60,
        )

    async def run_shell_command(self, serial: str, command: str) -> CommandResult:
        """Run a shell command on the device."""
        return await self._run_adb(
            ["shell", command],
            serial=serial,
        )

    async def capture_logcat(
        self,
        serial: str,
        lines: int = 1000,
        filter_spec: Optional[str] = None,
    ) -> CommandResult:
        """Capture logcat output from the device."""
        args = ["logcat", "-d", "-t", str(lines)]
        if filter_spec:
            args.append(filter_spec)
            
        return await self._run_adb(args, serial=serial, timeout=30)

    async def reboot(self, serial: str, mode: str = "normal") -> CommandResult:
        """Reboot the device."""
        args = ["reboot"]
        if mode == "recovery":
            args.append("recovery")
        elif mode == "bootloader":
            args.append("bootloader")
            
        return await self._run_adb(args, serial=serial)

    async def is_online(self, serial: str) -> bool:
        """Check if device is online."""
        result = await self._run_adb(["get-state"], serial=serial, timeout=5)
        return result.success and "device" in result.stdout

    # EmulatorAdapter methods

    async def start_emulator(self, avd_name: str, **options) -> Optional[str]:
        """Start an Android emulator."""
        try:
            cmd = [
                self.emulator_path,
                "-avd", avd_name,
                "-no-snapshot-save",
            ]
            
            # Add optional parameters
            if options.get("headless"):
                cmd.append("-no-window")
            if options.get("gpu"):
                cmd.extend(["-gpu", options["gpu"]])
            
            # Start emulator in background
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            
            # Wait for emulator to boot
            for _ in range(60):  # Wait up to 60 seconds
                await asyncio.sleep(1)
                devices = await self.discover_devices()
                for device in devices:
                    if device.serial.startswith("emulator-"):
                        # Wait for boot completion
                        result = await self._run_adb(
                            ["shell", "getprop", "sys.boot_completed"],
                            serial=device.serial,
                        )
                        if result.success and "1" in result.stdout:
                            return device.serial
            
            return None
        except Exception as e:
            logger.error(f"Failed to start emulator: {e}")
            return None

    async def stop_emulator(self, serial: str) -> bool:
        """Stop an Android emulator."""
        result = await self._run_adb(["emu", "kill"], serial=serial)
        return result.success

    async def list_avds(self) -> list[str]:
        """List available AVDs."""
        try:
            process = await asyncio.create_subprocess_exec(
                self.emulator_path,
                "-list-avds",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await process.communicate()
            
            avds = []
            for line in stdout.decode().strip().split("\n"):
                if line.strip():
                    avds.append(line.strip())
            return avds
        except Exception as e:
            logger.error(f"Failed to list AVDs: {e}")
            return []
