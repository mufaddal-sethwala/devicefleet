import { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Smartphone,
  Wifi,
  WifiOff,
  PlayCircle,
  CheckCircle,
  XCircle,
  Plus,
  RefreshCw,
  ArrowRight,
} from 'lucide-react';
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import StatsCard from '../components/StatsCard';
import DeviceCard from '../components/DeviceCard';
import JobCard from '../components/JobCard';
import JobBuilder from '../components/JobBuilder';
import { useDevices } from '../hooks/useDevices';
import { useJobs } from '../hooks/useJobs';
import { useAnalytics, useHourlyActivity } from '../hooks/useAnalytics';

export default function Dashboard() {
  const { devices, loading: devicesLoading, discover } = useDevices();
  const { jobs, loading: jobsLoading, refresh: refreshJobs } = useJobs();
  const { analytics } = useAnalytics();
  const { activity } = useHourlyActivity(24);
  const [showJobBuilder, setShowJobBuilder] = useState(false);

  const onlineDevices = devices.filter((d) => d.status === 'online');
  const recentJobs = jobs.slice(0, 5);

  const chartData = activity.map((item) => ({
    time: new Date(item.hour).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
    }),
    count: item.count,
  }));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Dashboard</h1>
          <p className="text-gray-400 mt-1">
            Monitor your Android test device fleet
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={discover}
            className="btn-secondary flex items-center gap-2"
          >
            <RefreshCw className="w-4 h-4" />
            Discover Devices
          </button>
          <button
            onClick={() => setShowJobBuilder(true)}
            className="btn-primary flex items-center gap-2"
          >
            <Plus className="w-4 h-4" />
            New Job
          </button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatsCard
          title="Total Devices"
          value={analytics?.devices.total_devices ?? 0}
          icon={<Smartphone className="w-6 h-6" />}
          color="default"
        />
        <StatsCard
          title="Online"
          value={analytics?.devices.online_devices ?? 0}
          icon={<Wifi className="w-6 h-6" />}
          color="green"
        />
        <StatsCard
          title="Jobs Completed"
          value={analytics?.jobs.completed_jobs ?? 0}
          icon={<CheckCircle className="w-6 h-6" />}
          color="blue"
        />
        <StatsCard
          title="Success Rate"
          value={`${analytics?.jobs.success_rate ?? 0}%`}
          icon={<PlayCircle className="w-6 h-6" />}
          color={
            (analytics?.jobs.success_rate ?? 0) >= 90
              ? 'green'
              : (analytics?.jobs.success_rate ?? 0) >= 70
              ? 'yellow'
              : 'red'
          }
        />
      </div>

      {/* Activity Chart */}
      <div className="card">
        <h2 className="text-lg font-medium text-white mb-4">Activity (24h)</h2>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={chartData}>
              <defs>
                <linearGradient id="colorCount" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#6366f1" stopOpacity={0.3} />
                  <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="time" stroke="#9CA3AF" fontSize={12} />
              <YAxis stroke="#9CA3AF" fontSize={12} />
              <Tooltip
                contentStyle={{
                  backgroundColor: '#1F2937',
                  border: '1px solid #374151',
                  borderRadius: '8px',
                }}
                labelStyle={{ color: '#9CA3AF' }}
              />
              <Area
                type="monotone"
                dataKey="count"
                stroke="#6366f1"
                fillOpacity={1}
                fill="url(#colorCount)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Devices Section */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-medium text-white">Online Devices</h2>
            <Link
              to="/devices"
              className="text-primary-400 hover:text-primary-300 text-sm flex items-center gap-1"
            >
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          
          {devicesLoading ? (
            <div className="card animate-pulse">
              <div className="h-20 bg-gray-700 rounded" />
            </div>
          ) : onlineDevices.length > 0 ? (
            <div className="space-y-3">
              {onlineDevices.slice(0, 4).map((device) => (
                <DeviceCard key={device.id} device={device} compact />
              ))}
            </div>
          ) : (
            <div className="card text-center py-8 text-gray-400">
              <WifiOff className="w-10 h-10 mx-auto mb-2 opacity-50" />
              <p>No online devices</p>
            </div>
          )}
        </div>

        {/* Jobs Section */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-medium text-white">Recent Jobs</h2>
            <Link
              to="/jobs"
              className="text-primary-400 hover:text-primary-300 text-sm flex items-center gap-1"
            >
              View all <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
          
          {jobsLoading ? (
            <div className="card animate-pulse">
              <div className="h-20 bg-gray-700 rounded" />
            </div>
          ) : recentJobs.length > 0 ? (
            <div className="space-y-3">
              {recentJobs.map((job) => (
                <JobCard key={job.id} job={job} />
              ))}
            </div>
          ) : (
            <div className="card text-center py-8 text-gray-400">
              <PlayCircle className="w-10 h-10 mx-auto mb-2 opacity-50" />
              <p>No jobs yet</p>
              <button
                onClick={() => setShowJobBuilder(true)}
                className="mt-2 text-primary-400 hover:text-primary-300 text-sm"
              >
                Create your first job
              </button>
            </div>
          )}
        </div>
      </div>

      {showJobBuilder && (
        <JobBuilder
          devices={devices}
          onClose={() => setShowJobBuilder(false)}
          onCreated={refreshJobs}
        />
      )}
    </div>
  );
}
