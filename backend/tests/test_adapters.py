"""Tests for device adapters."""

import pytest

from app.adapters.simulated import SimulatedDeviceAdapter


class TestSimulatedAdapter:
    """Tests for the simulated device adapter."""

    @pytest.mark.asyncio
    async def test_discover_devices(self, simulated_adapter):
        """Should discover all simulated devices."""
        devices = await simulated_adapter.discover_devices()
        
        assert len(devices) == 3
        for device in devices:
            assert device.serial.startswith("sim-")
            assert device.name is not None

    @pytest.mark.asyncio
    async def test_device_connect(self, simulated_adapter):
        """Should successfully connect to a simulated device."""
        devices = await simulated_adapter.discover_devices()
        serial = devices[0].serial
        
        result = await simulated_adapter.connect(serial)
        
        assert result is True

    @pytest.mark.asyncio
    async def test_device_disconnect(self, simulated_adapter):
        """Should successfully disconnect from a device."""
        devices = await simulated_adapter.discover_devices()
        serial = devices[0].serial
        
        await simulated_adapter.connect(serial)
        result = await simulated_adapter.disconnect(serial)
        
        assert result is True

    @pytest.mark.asyncio
    async def test_get_device_info(self, simulated_adapter):
        """Should return device information."""
        devices = await simulated_adapter.discover_devices()
        serial = devices[0].serial
        
        info = await simulated_adapter.get_device_info(serial)
        
        assert info is not None
        assert info.serial == serial
        assert info.android_version is not None

    @pytest.mark.asyncio
    async def test_get_health_metrics(self, simulated_adapter):
        """Should return health metrics for online device."""
        devices = await simulated_adapter.discover_devices()
        online_device = None
        
        for d in devices:
            if d.is_online:
                online_device = d
                break
        
        if online_device:
            metrics = await simulated_adapter.get_health_metrics(online_device.serial)
            
            assert metrics is not None
            assert 0 <= metrics.battery_level <= 100
            assert metrics.storage_total_gb is not None

    @pytest.mark.asyncio
    async def test_capture_screenshot(self, simulated_adapter):
        """Should capture a screenshot from device."""
        devices = await simulated_adapter.discover_devices()
        online_device = None
        
        for d in devices:
            if d.is_online:
                online_device = d
                break
        
        if online_device:
            capture = await simulated_adapter.capture_screenshot(online_device.serial)
            
            assert capture is not None
            assert capture.data is not None
            assert len(capture.data) > 0
            assert capture.width > 0
            assert capture.height > 0

    @pytest.mark.asyncio
    async def test_run_shell_command(self, simulated_adapter):
        """Should execute shell command on device."""
        devices = await simulated_adapter.discover_devices()
        online_device = None
        
        for d in devices:
            if d.is_online:
                online_device = d
                break
        
        if online_device:
            result = await simulated_adapter.run_shell_command(
                online_device.serial,
                "getprop ro.build.version.release"
            )
            
            assert result.success is True
            assert result.exit_code == 0

    @pytest.mark.asyncio
    async def test_install_apk(self, simulated_adapter):
        """Should simulate APK installation."""
        devices = await simulated_adapter.discover_devices()
        online_device = None
        
        for d in devices:
            if d.is_online:
                online_device = d
                break
        
        if online_device:
            result = await simulated_adapter.install_apk(
                online_device.serial,
                "/path/to/app.apk"
            )
            
            # Simulated has 95% success rate
            assert result.exit_code in [0, 1]

    @pytest.mark.asyncio
    async def test_capture_logcat(self, simulated_adapter):
        """Should capture logcat output."""
        devices = await simulated_adapter.discover_devices()
        online_device = None
        
        for d in devices:
            if d.is_online:
                online_device = d
                break
        
        if online_device:
            result = await simulated_adapter.capture_logcat(
                online_device.serial,
                lines=50
            )
            
            assert result.success is True
            assert len(result.stdout) > 0

    @pytest.mark.asyncio
    async def test_device_reboot(self, simulated_adapter):
        """Should simulate device reboot."""
        devices = await simulated_adapter.discover_devices()
        online_device = None
        
        for d in devices:
            if d.is_online:
                online_device = d
                break
        
        if online_device:
            result = await simulated_adapter.reboot(online_device.serial)
            
            assert result.success is True
            
            # Device should go offline temporarily
            is_online = await simulated_adapter.is_online(online_device.serial)
            assert is_online is False

    @pytest.mark.asyncio
    async def test_list_avds(self, simulated_adapter):
        """Should list available AVDs."""
        avds = await simulated_adapter.list_avds()
        
        assert isinstance(avds, list)
        assert len(avds) > 0

    @pytest.mark.asyncio
    async def test_connect_nonexistent_device(self, simulated_adapter):
        """Should fail to connect to non-existent device."""
        result = await simulated_adapter.connect("nonexistent-device")
        
        assert result is False

    @pytest.mark.asyncio
    async def test_health_metrics_offline_device(self, simulated_adapter):
        """Should return None for offline device health metrics."""
        devices = await simulated_adapter.discover_devices()
        serial = devices[0].serial
        
        # Disconnect device
        await simulated_adapter.disconnect(serial)
        
        metrics = await simulated_adapter.get_health_metrics(serial)
        
        assert metrics is None
