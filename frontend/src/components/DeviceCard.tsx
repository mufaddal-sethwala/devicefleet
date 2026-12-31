import { Link } from 'react-router-dom';
import {
  Smartphone,
  Monitor,
  Cpu,
  Battery,
  HardDrive,
  Wifi,
  WifiOff,
  AlertCircle,
  Clock,
} from 'lucide-react';
import clsx from 'clsx';
import type { Device } from '../types';
import { formatRelativeTime, formatPercent } from '../utils/format';

interface DeviceCardProps {
  device: Device;
  compact?: boolean;
}

const statusConfig = {
  online: { color: 'badge-green', label: 'Online', icon: Wifi },
  offline: { color: 'badge-gray', label: 'Offline', icon: WifiOff },
  busy: { color: 'badge-yellow', label: 'Busy', icon: Clock },
  error: { color: 'badge-red', label: 'Error', icon: AlertCircle },
};

const typeIcons = {
  physical: Smartphone,
  emulator: Monitor,
  simulated: Cpu,
};

export default function DeviceCard({ device, compact = false }: DeviceCardProps) {
  const status = statusConfig[device.status];
  const TypeIcon = typeIcons[device.device_type];

  if (compact) {
    return (
      <Link
        to={`/devices/${device.id}`}
        className="card hover:border-primary-500/50 transition-colors cursor-pointer"
      >
        <div className="flex items-center gap-4">
          <div
            className={clsx(
              'w-12 h-12 rounded-xl flex items-center justify-center',
              device.status === 'online' ? 'bg-green-500/20' : 'bg-gray-700'
            )}
          >
            <TypeIcon
              className={clsx(
                'w-6 h-6',
                device.status === 'online' ? 'text-green-400' : 'text-gray-400'
              )}
            />
          </div>

          <div className="flex-1 min-w-0">
            <h3 className="font-medium text-white truncate">{device.name}</h3>
            <p className="text-sm text-gray-400">{device.serial}</p>
          </div>

          <span className={status.color}>
            <status.icon className="w-3 h-3 mr-1" />
            {status.label}
          </span>
        </div>
      </Link>
    );
  }

  return (
    <Link
      to={`/devices/${device.id}`}
      className="card hover:border-primary-500/50 transition-colors cursor-pointer block"
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3">
          <div
            className={clsx(
              'w-12 h-12 rounded-xl flex items-center justify-center',
              device.status === 'online' ? 'bg-green-500/20' : 'bg-gray-700'
            )}
          >
            <TypeIcon
              className={clsx(
                'w-6 h-6',
                device.status === 'online' ? 'text-green-400' : 'text-gray-400'
              )}
            />
          </div>
          <div>
            <h3 className="font-medium text-white">{device.name}</h3>
            <p className="text-sm text-gray-400">{device.serial}</p>
          </div>
        </div>
        <span className={status.color}>
          <status.icon className="w-3 h-3 mr-1" />
          {status.label}
        </span>
      </div>

      <div className="grid grid-cols-2 gap-4 text-sm">
        <div className="flex items-center gap-2 text-gray-400">
          <span className="text-xs uppercase tracking-wider">Android</span>
          <span className="text-white font-medium">
            {device.android_version || 'N/A'}
          </span>
        </div>

        <div className="flex items-center gap-2 text-gray-400">
          <span className="text-xs uppercase tracking-wider">Model</span>
          <span className="text-white font-medium truncate">
            {device.model || 'Unknown'}
          </span>
        </div>
      </div>

      {device.status === 'online' && (
        <div className="mt-4 pt-4 border-t border-gray-700/50">
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center">
              <div className="flex items-center justify-center gap-1 text-gray-400 mb-1">
                <Battery className="w-4 h-4" />
              </div>
              <div
                className={clsx(
                  'text-lg font-semibold',
                  device.battery_level && device.battery_level < 20
                    ? 'text-red-400'
                    : device.battery_level && device.battery_level < 50
                    ? 'text-yellow-400'
                    : 'text-green-400'
                )}
              >
                {formatPercent(device.battery_level)}
              </div>
            </div>

            <div className="text-center">
              <div className="flex items-center justify-center gap-1 text-gray-400 mb-1">
                <HardDrive className="w-4 h-4" />
              </div>
              <div
                className={clsx(
                  'text-lg font-semibold',
                  device.storage_used_percent && device.storage_used_percent > 90
                    ? 'text-red-400'
                    : device.storage_used_percent && device.storage_used_percent > 70
                    ? 'text-yellow-400'
                    : 'text-white'
                )}
              >
                {formatPercent(device.storage_used_percent)}
              </div>
            </div>

            <div className="text-center">
              <div className="flex items-center justify-center gap-1 text-gray-400 mb-1">
                <Cpu className="w-4 h-4" />
              </div>
              <div className="text-lg font-semibold text-white">
                {formatPercent(device.cpu_usage)}
              </div>
            </div>
          </div>
        </div>
      )}

      {device.last_heartbeat && (
        <div className="mt-3 text-xs text-gray-500">
          Last seen {formatRelativeTime(device.last_heartbeat)}
        </div>
      )}
    </Link>
  );
}
