import { useParams, Link } from 'react-router-dom';
import {
  ArrowLeft,
  Smartphone,
  Wifi,
  WifiOff,
  Battery,
  HardDrive,
  Cpu,
  MemoryStick,
  RefreshCw,
} from 'lucide-react';
import ScreenViewer from '../components/ScreenViewer';
import JobCard from '../components/JobCard';
import { useDevice } from '../hooks/useDevices';
import { useJobs } from '../hooks/useJobs';
import { formatRelativeTime, formatBytes, formatPercent } from '../utils/format';

export default function DeviceDetail() {
  const { id } = useParams<{ id: string }>();
  const deviceId = Number(id);
  const { device, loading, error } = useDevice(deviceId);
  const { jobs } = useJobs({ device_id: deviceId });

  if (loading) {
    return (
      <div className="animate-pulse space-y-6">
        <div className="h-8 w-48 bg-gray-700 rounded" />
        <div className="card h-64 bg-gray-700" />
      </div>
    );
  }

  if (error || !device) {
    return (
      <div className="card text-center py-12">
        <p className="text-red-400">Device not found</p>
        <Link to="/devices" className="text-primary-400 mt-2 inline-block">
          Back to devices
        </Link>
      </div>
    );
  }

  const isOnline = device.status === 'online';

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to="/devices"
          className="p-2 text-gray-400 hover:text-white rounded-lg hover:bg-gray-800"
        >
          <ArrowLeft className="w-5 h-5" />
        </Link>
        <div className="flex-1">
          <h1 className="text-2xl font-bold text-white">{device.name}</h1>
          <p className="text-gray-400">{device.serial}</p>
        </div>
        <span
          className={
            isOnline
              ? 'badge-green'
              : device.status === 'error'
              ? 'badge-red'
              : 'badge-gray'
          }
        >
          {isOnline ? (
            <Wifi className="w-3 h-3 mr-1" />
          ) : (
            <WifiOff className="w-3 h-3 mr-1" />
          )}
          {device.status.charAt(0).toUpperCase() + device.status.slice(1)}
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Device Info */}
        <div className="lg:col-span-2 space-y-6">
          {/* Basic Info */}
          <div className="card">
            <h2 className="text-lg font-medium text-white mb-4">Device Info</h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-sm text-gray-400">Model</label>
                <p className="text-white font-medium">{device.model || 'Unknown'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-400">Manufacturer</label>
                <p className="text-white font-medium">{device.manufacturer || 'Unknown'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-400">Android Version</label>
                <p className="text-white font-medium">{device.android_version || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-400">SDK Level</label>
                <p className="text-white font-medium">{device.sdk_version || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-400">Screen Resolution</label>
                <p className="text-white font-medium">{device.screen_resolution || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-400">Type</label>
                <p className="text-white font-medium capitalize">{device.device_type}</p>
              </div>
              {device.ip_address && (
                <div>
                  <label className="text-sm text-gray-400">IP Address</label>
                  <p className="text-white font-medium">{device.ip_address}</p>
                </div>
              )}
              {device.last_heartbeat && (
                <div>
                  <label className="text-sm text-gray-400">Last Seen</label>
                  <p className="text-white font-medium">
                    {formatRelativeTime(device.last_heartbeat)}
                  </p>
                </div>
              )}
            </div>
          </div>

          {/* Health Metrics */}
          {isOnline && (
            <div className="card">
              <h2 className="text-lg font-medium text-white mb-4">Health Metrics</h2>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="text-center p-4 bg-gray-700/50 rounded-lg">
                  <Battery className="w-6 h-6 mx-auto text-gray-400 mb-2" />
                  <p className="text-2xl font-bold text-white">
                    {formatPercent(device.battery_level)}
                  </p>
                  <p className="text-sm text-gray-400">Battery</p>
                </div>
                <div className="text-center p-4 bg-gray-700/50 rounded-lg">
                  <HardDrive className="w-6 h-6 mx-auto text-gray-400 mb-2" />
                  <p className="text-2xl font-bold text-white">
                    {formatPercent(device.storage_used_percent)}
                  </p>
                  <p className="text-sm text-gray-400">
                    Storage ({device.storage_free_gb ? formatBytes(device.storage_free_gb) : 'N/A'} free)
                  </p>
                </div>
                <div className="text-center p-4 bg-gray-700/50 rounded-lg">
                  <Cpu className="w-6 h-6 mx-auto text-gray-400 mb-2" />
                  <p className="text-2xl font-bold text-white">
                    {formatPercent(device.cpu_usage)}
                  </p>
                  <p className="text-sm text-gray-400">CPU</p>
                </div>
                <div className="text-center p-4 bg-gray-700/50 rounded-lg">
                  <MemoryStick className="w-6 h-6 mx-auto text-gray-400 mb-2" />
                  <p className="text-2xl font-bold text-white">
                    {formatPercent(device.memory_usage)}
                  </p>
                  <p className="text-sm text-gray-400">Memory</p>
                </div>
              </div>
            </div>
          )}

          {/* Recent Jobs */}
          <div className="card">
            <h2 className="text-lg font-medium text-white mb-4">Recent Jobs</h2>
            {jobs.length > 0 ? (
              <div className="space-y-3">
                {jobs.slice(0, 5).map((job) => (
                  <JobCard key={job.id} job={job} showDevice={false} />
                ))}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-4">
                No jobs run on this device yet
              </p>
            )}
          </div>
        </div>

        {/* Screen Viewer */}
        <div className="lg:col-span-1">
          {isOnline ? (
            <ScreenViewer
              deviceId={device.id}
              deviceName={device.name}
              autoRefresh={false}
            />
          ) : (
            <div className="card text-center py-12">
              <WifiOff className="w-10 h-10 mx-auto text-gray-500 mb-2" />
              <p className="text-gray-400">Device is offline</p>
              <p className="text-sm text-gray-500 mt-1">
                Screenshots unavailable
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
