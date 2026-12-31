import { useState } from 'react';
import { RefreshCw, Grid3X3, List, Filter } from 'lucide-react';
import DeviceCard from '../components/DeviceCard';
import { useDevices } from '../hooks/useDevices';
import type { DeviceStatus } from '../types';

export default function Devices() {
  const { devices, loading, discover } = useDevices();
  const [view, setView] = useState<'grid' | 'list'>('grid');
  const [statusFilter, setStatusFilter] = useState<DeviceStatus | 'all'>('all');

  const filteredDevices = devices.filter(
    (d) => statusFilter === 'all' || d.status === statusFilter
  );

  const statusCounts = {
    all: devices.length,
    online: devices.filter((d) => d.status === 'online').length,
    offline: devices.filter((d) => d.status === 'offline').length,
    busy: devices.filter((d) => d.status === 'busy').length,
    error: devices.filter((d) => d.status === 'error').length,
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Devices</h1>
          <p className="text-gray-400 mt-1">
            Manage your Android test device fleet
          </p>
        </div>
        <button
          onClick={discover}
          disabled={loading}
          className="btn-primary flex items-center gap-2"
        >
          <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Discover Devices
        </button>
      </div>

      {/* Filters */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-gray-400" />
          <div className="flex items-center gap-1 bg-gray-800 rounded-lg p-1">
            {(['all', 'online', 'offline', 'busy', 'error'] as const).map((status) => (
              <button
                key={status}
                onClick={() => setStatusFilter(status)}
                className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                  statusFilter === status
                    ? 'bg-primary-600 text-white'
                    : 'text-gray-400 hover:text-white'
                }`}
              >
                {status.charAt(0).toUpperCase() + status.slice(1)}
                <span className="ml-1 text-xs opacity-70">
                  ({statusCounts[status]})
                </span>
              </button>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-1 bg-gray-800 rounded-lg p-1">
          <button
            onClick={() => setView('grid')}
            className={`p-2 rounded ${
              view === 'grid'
                ? 'bg-gray-700 text-white'
                : 'text-gray-400 hover:text-white'
            }`}
          >
            <Grid3X3 className="w-4 h-4" />
          </button>
          <button
            onClick={() => setView('list')}
            className={`p-2 rounded ${
              view === 'list'
                ? 'bg-gray-700 text-white'
                : 'text-gray-400 hover:text-white'
            }`}
          >
            <List className="w-4 h-4" />
          </button>
        </div>
      </div>

      {/* Device Grid/List */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="card animate-pulse">
              <div className="h-32 bg-gray-700 rounded" />
            </div>
          ))}
        </div>
      ) : filteredDevices.length > 0 ? (
        <div
          className={
            view === 'grid'
              ? 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4'
              : 'space-y-3'
          }
        >
          {filteredDevices.map((device) => (
            <DeviceCard
              key={device.id}
              device={device}
              compact={view === 'list'}
            />
          ))}
        </div>
      ) : (
        <div className="card text-center py-12 text-gray-400">
          <p>No devices found matching the filter</p>
        </div>
      )}
    </div>
  );
}
