"""Simulated device adapter for testing and demos."""

import asyncio
import base64
import io
import random
from datetime import datetime
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

from app.adapters.base import (
    CommandResult,
    DeviceAdapter,
    DeviceInfo,
    EmulatorAdapter,
    HealthMetrics,
    ScreenCapture,
)

# Sample device configurations for simulation
SIMULATED_DEVICES = [
    {
        "serial": "sim-pixel-7",
        "name": "Pixel 7 (Simulated)",
        "model": "Pixel 7",
        "manufacturer": "Google",
        "android_version": "14",
        "sdk_version": 34,
        "screen_resolution": "1080x2400",
    },
    {
        "serial": "sim-pixel-6a",
        "name": "Pixel 6a (Simulated)",
        "model": "Pixel 6a",
        "manufacturer": "Google",
        "android_version": "13",
        "sdk_version": 33,
        "screen_resolution": "1080x2400",
    },
    {
        "serial": "sim-galaxy-s23",
        "name": "Galaxy S23 (Simulated)",
        "model": "SM-S911B",
        "manufacturer": "Samsung",
        "android_version": "14",
        "sdk_version": 34,
        "screen_resolution": "1080x2340",
    },
    {
        "serial": "sim-galaxy-a54",
        "name": "Galaxy A54 (Simulated)",
        "model": "SM-A546B",
        "manufacturer": "Samsung",
        "android_version": "13",
        "sdk_version": 33,
        "screen_resolution": "1080x2340",
    },
    {
        "serial": "sim-oneplus-11",
        "name": "OnePlus 11 (Simulated)",
        "model": "CPH2449",
        "manufacturer": "OnePlus",
        "android_version": "14",
        "sdk_version": 34,
        "screen_resolution": "1440x3216",
    },
    {
        "serial": "sim-emulator-1",
        "name": "Emulator API 34 (Simulated)",
        "model": "sdk_gphone64_x86_64",
        "manufacturer": "Google",
        "android_version": "14",
        "sdk_version": 34,
        "screen_resolution": "1080x2400",
        "is_emulator": True,
    },
]


class SimulatedDeviceAdapter(DeviceAdapter, EmulatorAdapter):
    """Simulated device adapter for testing without real devices.
    
    This adapter creates virtual devices that behave like real Android
    devices, allowing the application to be fully demonstrated without
    any hardware dependencies.
    """

    def __init__(self, device_count: int = 6):
        """Initialize the simulated adapter.
        
        Args:
            device_count: Number of simulated devices to create.
        """
        self._device_count = min(device_count, len(SIMULATED_DEVICES))
        self._devices: dict[str, dict] = {}
        self._online_devices: set[str] = set()
        self._running_emulators: dict[str, int] = {}
        self._initialize_devices()

    def _initialize_devices(self) -> None:
        """Initialize simulated devices with random states."""
        for i in range(self._device_count):
            config = SIMULATED_DEVICES[i].copy()
            serial = config["serial"]
            self._devices[serial] = {
                **config,
                "battery_level": random.randint(20, 100),
                "storage_total_gb": random.choice([64, 128, 256]),
                "storage_free_gb": random.uniform(10, 50),
                "cpu_usage": random.uniform(5, 40),
                "memory_usage": random.uniform(30, 70),
                "ip_address": f"192.168.1.{100 + i}",
                "adb_port": 5555 + i,
            }
            # Most devices start online
            if random.random() > 0.2:
                self._online_devices.add(serial)

    async def connect(self, serial: str) -> bool:
        """Simulate connecting to a device."""
        await asyncio.sleep(0.1)  # Simulate connection delay
        if serial in self._devices:
            self._online_devices.add(serial)
            return True
        return False

    async def disconnect(self, serial: str) -> bool:
        """Simulate disconnecting from a device."""
        await asyncio.sleep(0.05)
        self._online_devices.discard(serial)
        return True

    async def discover_devices(self) -> list[DeviceInfo]:
        """Return all simulated devices."""
        await asyncio.sleep(0.2)  # Simulate discovery time
        devices = []
        for serial, data in self._devices.items():
            devices.append(DeviceInfo(
                serial=serial,
                name=data["name"],
                model=data.get("model"),
                manufacturer=data.get("manufacturer"),
                android_version=data.get("android_version"),
                sdk_version=data.get("sdk_version"),
                screen_resolution=data.get("screen_resolution"),
                is_online=serial in self._online_devices,
                ip_address=data.get("ip_address"),
                adb_port=data.get("adb_port"),
            ))
        return devices

    async def get_device_info(self, serial: str) -> Optional[DeviceInfo]:
        """Get info for a specific simulated device."""
        await asyncio.sleep(0.05)
        data = self._devices.get(serial)
        if not data:
            return None
        return DeviceInfo(
            serial=serial,
            name=data["name"],
            model=data.get("model"),
            manufacturer=data.get("manufacturer"),
            android_version=data.get("android_version"),
            sdk_version=data.get("sdk_version"),
            screen_resolution=data.get("screen_resolution"),
            is_online=serial in self._online_devices,
            ip_address=data.get("ip_address"),
            adb_port=data.get("adb_port"),
        )

    async def get_health_metrics(self, serial: str) -> Optional[HealthMetrics]:
        """Get simulated health metrics with realistic variations."""
        await asyncio.sleep(0.1)
        data = self._devices.get(serial)
        if not data or serial not in self._online_devices:
            return None

        # Add slight variations to simulate real device behavior
        battery_drain = random.uniform(-2, 0.5)
        cpu_variation = random.uniform(-5, 10)
        memory_variation = random.uniform(-3, 5)

        data["battery_level"] = max(5, min(100, data["battery_level"] + battery_drain))
        data["cpu_usage"] = max(0, min(100, data["cpu_usage"] + cpu_variation))
        data["memory_usage"] = max(0, min(100, data["memory_usage"] + memory_variation))

        return HealthMetrics(
            battery_level=int(data["battery_level"]),
            storage_total_gb=data["storage_total_gb"],
            storage_free_gb=data["storage_free_gb"],
            cpu_usage=round(data["cpu_usage"], 1),
            memory_usage=round(data["memory_usage"], 1),
        )

    async def capture_screenshot(self, serial: str) -> Optional[ScreenCapture]:
        """Generate a simulated screenshot."""
        await asyncio.sleep(0.3)  # Simulate capture time
        data = self._devices.get(serial)
        if not data or serial not in self._online_devices:
            return None

        # Parse resolution
        resolution = data.get("screen_resolution", "1080x2400")
        width, height = map(int, resolution.split("x"))

        # Create a simulated Android screen
        image = self._generate_android_screen(width, height, data)
        
        # Convert to bytes
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)

        return ScreenCapture(
            data=buffer.getvalue(),
            width=width,
            height=height,
            format="png",
        )

    def _generate_android_screen(
        self,
        width: int,
        height: int,
        device_data: dict,
    ) -> Image.Image:
        """Generate a realistic Android home screen image."""
        # Create base image with gradient background
        image = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(image)

        # Draw gradient background (dark theme)
        for y in range(height):
            ratio = y / height
            r = int(25 + (15 * ratio))
            g = int(25 + (20 * ratio))
            b = int(35 + (25 * ratio))
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        # Draw status bar
        status_bar_height = 80
        draw.rectangle(
            [(0, 0), (width, status_bar_height)],
            fill=(20, 20, 30),
        )

        # Draw time in status bar
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32)
            small_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
        except OSError:
            font = ImageFont.load_default()
            small_font = font

        current_time = datetime.now().strftime("%H:%M")
        draw.text((40, 25), current_time, fill=(255, 255, 255), font=font)

        # Draw battery indicator
        battery = int(device_data.get("battery_level", 85))
        battery_text = f"{battery}%"
        draw.text((width - 100, 28), battery_text, fill=(255, 255, 255), font=small_font)

        # Draw app grid (3x4 visible)
        app_names = ["Camera", "Photos", "Settings", "Messages", "Phone", "Chrome",
                     "Maps", "Gmail", "Calendar", "Clock", "Files", "Play Store"]
        
        icon_size = 120
        grid_start_x = (width - (3 * icon_size + 2 * 60)) // 2
        grid_start_y = 300

        for i, app in enumerate(app_names[:12]):
            row = i // 3
            col = i % 3
            x = grid_start_x + col * (icon_size + 60)
            y = grid_start_y + row * (icon_size + 100)

            # Draw app icon (rounded square)
            icon_color = [
                (66, 133, 244),   # Blue
                (234, 67, 53),    # Red
                (251, 188, 4),    # Yellow
                (52, 168, 83),    # Green
                (103, 58, 183),   # Purple
                (255, 152, 0),    # Orange
            ][i % 6]
            
            draw.rounded_rectangle(
                [(x, y), (x + icon_size, y + icon_size)],
                radius=25,
                fill=icon_color,
            )
            
            # Draw app name
            text_bbox = draw.textbbox((0, 0), app, font=small_font)
            text_width = text_bbox[2] - text_bbox[0]
            text_x = x + (icon_size - text_width) // 2
            draw.text(
                (text_x, y + icon_size + 15),
                app,
                fill=(200, 200, 200),
                font=small_font,
            )

        # Draw navigation bar
        nav_bar_height = 100
        draw.rectangle(
            [(0, height - nav_bar_height), (width, height)],
            fill=(15, 15, 20),
        )

        # Draw nav buttons (back, home, recent)
        nav_y = height - nav_bar_height + 30
        button_positions = [width // 4, width // 2, 3 * width // 4]
        
        for x in button_positions:
            draw.ellipse(
                [(x - 20, nav_y), (x + 20, nav_y + 40)],
                outline=(100, 100, 100),
                width=3,
            )

        # Add device info watermark
        device_name = device_data.get("name", "Unknown Device")
        draw.text(
            (40, height - nav_bar_height - 50),
            f"DeviceFleet - {device_name}",
            fill=(80, 80, 80),
            font=small_font,
        )

        return image

    async def install_apk(self, serial: str, apk_path: str) -> CommandResult:
        """Simulate APK installation."""
        if serial not in self._online_devices:
            return CommandResult(
                success=False,
                stderr="Device not connected",
                exit_code=1,
            )

        # Simulate installation time
        await asyncio.sleep(random.uniform(2, 5))
        
        # 95% success rate
        if random.random() > 0.05:
            return CommandResult(
                success=True,
                stdout=f"Success: installed {apk_path}",
                exit_code=0,
                duration_ms=random.uniform(2000, 5000),
            )
        else:
            return CommandResult(
                success=False,
                stderr="INSTALL_FAILED_INSUFFICIENT_STORAGE",
                exit_code=1,
                duration_ms=random.uniform(1000, 2000),
            )

    async def uninstall_app(self, serial: str, package_name: str) -> CommandResult:
        """Simulate app uninstallation."""
        if serial not in self._online_devices:
            return CommandResult(success=False, stderr="Device not connected", exit_code=1)

        await asyncio.sleep(random.uniform(0.5, 2))
        return CommandResult(
            success=True,
            stdout=f"Success: uninstalled {package_name}",
            exit_code=0,
            duration_ms=random.uniform(500, 2000),
        )

    async def run_shell_command(self, serial: str, command: str) -> CommandResult:
        """Simulate shell command execution."""
        if serial not in self._online_devices:
            return CommandResult(success=False, stderr="Device not connected", exit_code=1)

        await asyncio.sleep(random.uniform(0.1, 0.5))
        
        # Simulate some common commands
        if "getprop" in command:
            return CommandResult(
                success=True,
                stdout=self._devices[serial].get("android_version", "14"),
                exit_code=0,
            )
        elif "pm list packages" in command:
            return CommandResult(
                success=True,
                stdout="package:com.android.settings\npackage:com.android.chrome\n",
                exit_code=0,
            )
        
        return CommandResult(
            success=True,
            stdout="Command executed successfully",
            exit_code=0,
            duration_ms=random.uniform(100, 500),
        )

    async def capture_logcat(
        self,
        serial: str,
        lines: int = 1000,
        filter_spec: Optional[str] = None,
    ) -> CommandResult:
        """Simulate logcat capture."""
        if serial not in self._online_devices:
            return CommandResult(success=False, stderr="Device not connected", exit_code=1)

        await asyncio.sleep(random.uniform(0.5, 2))

        # Generate realistic-looking logcat output
        log_levels = ["V", "D", "I", "W", "E"]
        tags = ["ActivityManager", "WindowManager", "System.out", "DeviceFleet", "InputReader"]
        
        log_lines = []
        for _ in range(min(lines, 100)):
            level = random.choice(log_levels)
            tag = random.choice(tags)
            msg = f"Sample log message at {datetime.now().isoformat()}"
            log_lines.append(f"01-15 12:34:56.789 1234 5678 {level} {tag}: {msg}")

        return CommandResult(
            success=True,
            stdout="\n".join(log_lines),
            exit_code=0,
            duration_ms=random.uniform(500, 2000),
        )

    async def reboot(self, serial: str, mode: str = "normal") -> CommandResult:
        """Simulate device reboot."""
        if serial not in self._online_devices:
            return CommandResult(success=False, stderr="Device not connected", exit_code=1)

        # Device goes offline during reboot
        self._online_devices.discard(serial)
        await asyncio.sleep(2)

        # Schedule device to come back online
        async def bring_online():
            await asyncio.sleep(random.uniform(5, 10))
            self._online_devices.add(serial)
            # Reset battery to simulate charging during reboot
            self._devices[serial]["battery_level"] = min(
                100, self._devices[serial]["battery_level"] + 5
            )

        asyncio.create_task(bring_online())

        return CommandResult(
            success=True,
            stdout=f"Rebooting device in {mode} mode",
            exit_code=0,
        )

    async def is_online(self, serial: str) -> bool:
        """Check if simulated device is online."""
        return serial in self._online_devices

    # EmulatorAdapter methods

    async def start_emulator(self, avd_name: str, **options) -> Optional[str]:
        """Simulate starting an emulator."""
        await asyncio.sleep(random.uniform(5, 10))
        
        # Find or create emulator device
        for serial, data in self._devices.items():
            if data.get("is_emulator") and serial not in self._running_emulators:
                pid = random.randint(10000, 99999)
                self._running_emulators[serial] = pid
                self._online_devices.add(serial)
                return serial
        
        return None

    async def stop_emulator(self, serial: str) -> bool:
        """Simulate stopping an emulator."""
        if serial in self._running_emulators:
            del self._running_emulators[serial]
            self._online_devices.discard(serial)
            await asyncio.sleep(1)
            return True
        return False

    async def list_avds(self) -> list[str]:
        """Return list of simulated AVDs."""
        return ["Pixel_7_API_34", "Pixel_6_API_33", "Medium_Phone_API_34"]

    def get_device_count(self) -> int:
        """Get number of simulated devices."""
        return len(self._devices)

    def set_device_online(self, serial: str, online: bool = True) -> None:
        """Manually set device online status (for testing)."""
        if online:
            self._online_devices.add(serial)
        else:
            self._online_devices.discard(serial)
