import { useState, useEffect, useCallback } from 'react';
import type { Device } from '../types';
import * as api from '../services/api';
import { socketService } from '../services/socket';

export function useDevices() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDevices = useCallback(async () => {
    try {
      setLoading(true);
      const response = await api.getDevices();
      setDevices(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch devices');
      console.error('Error fetching devices:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  const discoverDevices = useCallback(async () => {
    try {
      setLoading(true);
      const response = await api.discoverDevices();
      setDevices(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to discover devices');
      console.error('Error discovering devices:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDevices();

    // Subscribe to device updates via socket
    const unsubscribe = socketService.on('device_update', (data) => {
      const updatedDevice = data as Device;
      setDevices((prev) =>
        prev.map((d) => (d.id === updatedDevice.id ? updatedDevice : d))
      );
    });

    return () => {
      unsubscribe();
    };
  }, [fetchDevices]);

  return {
    devices,
    loading,
    error,
    refresh: fetchDevices,
    discover: discoverDevices,
  };
}

export function useDevice(id: number) {
  const [device, setDevice] = useState<Device | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchDevice = async () => {
      try {
        setLoading(true);
        const response = await api.getDevice(id);
        setDevice(response.data);
        setError(null);
      } catch (err) {
        setError('Failed to fetch device');
        console.error('Error fetching device:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchDevice();

    // Subscribe to this device's updates
    socketService.subscribeToDevice(id);
    const unsubscribe = socketService.on('device_update', (data) => {
      const updatedDevice = data as Device;
      if (updatedDevice.id === id) {
        setDevice(updatedDevice);
      }
    });

    return () => {
      socketService.unsubscribeFromDevice(id);
      unsubscribe();
    };
  }, [id]);

  return { device, loading, error };
}
