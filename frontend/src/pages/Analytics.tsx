import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import {
  Smartphone,
  Wifi,
  WifiOff,
  PlayCircle,
  CheckCircle,
  XCircle,
} from 'lucide-react';
import StatsCard from '../components/StatsCard';
import { useAnalytics } from '../hooks/useAnalytics';

const COLORS = ['#22c55e', '#6b7280', '#f59e0b', '#ef4444'];

export default function Analytics() {
  const { analytics, loading } = useAnalytics();

  if (loading || !analytics) {
    return (
      <div className="space-y-6 animate-pulse">
        <div className="h-8 w-48 bg-gray-700 rounded" />
        <div className="grid grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="card h-32 bg-gray-700" />
          ))}
        </div>
      </div>
    );
  }

  const deviceStatusData = [
    { name: 'Online', value: analytics.devices.online_devices, color: '#22c55e' },
    { name: 'Offline', value: analytics.devices.offline_devices, color: '#6b7280' },
    { name: 'Busy', value: analytics.devices.busy_devices, color: '#f59e0b' },
    { name: 'Error', value: analytics.devices.error_devices, color: '#ef4444' },
  ].filter((d) => d.value > 0);

  const jobStatusData = [
    { name: 'Completed', value: analytics.jobs.completed_jobs, color: '#22c55e' },
    { name: 'Failed', value: analytics.jobs.failed_jobs, color: '#ef4444' },
    { name: 'Running', value: analytics.jobs.running_jobs, color: '#f59e0b' },
    { name: 'Pending', value: analytics.jobs.pending_jobs, color: '#6b7280' },
  ].filter((d) => d.value > 0);

  const deviceTypeData = [
    { name: 'Physical', count: analytics.devices.physical_devices },
    { name: 'Emulator', count: analytics.devices.emulators },
    { name: 'Simulated', count: analytics.devices.simulated_devices },
  ];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Analytics</h1>
        <p className="text-gray-400 mt-1">
          Device fleet and job execution insights
        </p>
      </div>

      {/* Device Stats */}
      <div>
        <h2 className="text-lg font-medium text-white mb-4">Device Overview</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatsCard
            title="Total Devices"
            value={analytics.devices.total_devices}
            icon={<Smartphone className="w-6 h-6" />}
            color="default"
          />
          <StatsCard
            title="Online"
            value={analytics.devices.online_devices}
            icon={<Wifi className="w-6 h-6" />}
            color="green"
          />
          <StatsCard
            title="Offline"
            value={analytics.devices.offline_devices}
            icon={<WifiOff className="w-6 h-6" />}
            color="default"
          />
          <StatsCard
            title="Avg Battery"
            value={
              analytics.devices.avg_battery_level
                ? `${Math.round(analytics.devices.avg_battery_level)}%`
                : 'N/A'
            }
            icon={<Smartphone className="w-6 h-6" />}
            color={
              (analytics.devices.avg_battery_level ?? 0) > 50
                ? 'green'
                : (analytics.devices.avg_battery_level ?? 0) > 20
                ? 'yellow'
                : 'red'
            }
          />
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Device Status Pie */}
        <div className="card">
          <h2 className="text-lg font-medium text-white mb-4">Device Status</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={deviceStatusData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {deviceStatusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1F2937',
                    border: '1px solid #374151',
                    borderRadius: '8px',
                  }}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Device Types Bar */}
        <div className="card">
          <h2 className="text-lg font-medium text-white mb-4">Device Types</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={deviceTypeData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis dataKey="name" stroke="#9CA3AF" />
                <YAxis stroke="#9CA3AF" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1F2937',
                    border: '1px solid #374151',
                    borderRadius: '8px',
                  }}
                />
                <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Job Stats */}
      <div>
        <h2 className="text-lg font-medium text-white mb-4">Job Execution</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <StatsCard
            title="Total Jobs"
            value={analytics.jobs.total_jobs}
            icon={<PlayCircle className="w-6 h-6" />}
            color="default"
          />
          <StatsCard
            title="Completed"
            value={analytics.jobs.completed_jobs}
            icon={<CheckCircle className="w-6 h-6" />}
            color="green"
          />
          <StatsCard
            title="Failed"
            value={analytics.jobs.failed_jobs}
            icon={<XCircle className="w-6 h-6" />}
            color="red"
          />
          <StatsCard
            title="Success Rate"
            value={`${analytics.jobs.success_rate}%`}
            icon={<PlayCircle className="w-6 h-6" />}
            color={
              analytics.jobs.success_rate >= 90
                ? 'green'
                : analytics.jobs.success_rate >= 70
                ? 'yellow'
                : 'red'
            }
          />
        </div>
      </div>

      {/* Job Status Pie */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-medium text-white mb-4">Job Status Distribution</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={jobStatusData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {jobStatusData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1F2937',
                    border: '1px solid #374151',
                    borderRadius: '8px',
                  }}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <h2 className="text-lg font-medium text-white mb-4">Job Volume</h2>
          <div className="grid grid-cols-2 gap-4">
            <div className="text-center p-6 bg-gray-700/50 rounded-lg">
              <p className="text-4xl font-bold text-white">
                {analytics.jobs.jobs_last_24h}
              </p>
              <p className="text-gray-400 mt-2">Last 24 hours</p>
            </div>
            <div className="text-center p-6 bg-gray-700/50 rounded-lg">
              <p className="text-4xl font-bold text-white">
                {analytics.jobs.jobs_last_7d}
              </p>
              <p className="text-gray-400 mt-2">Last 7 days</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
