import { useState, useEffect } from 'react';
import {
  Activity as ActivityIcon,
  Smartphone,
  PlayCircle,
  FolderKanban,
  Settings,
} from 'lucide-react';
import { getActivities } from '../services/api';
import type { ActivityLog } from '../types';
import { formatRelativeTime } from '../utils/format';

const entityIcons: Record<string, typeof Smartphone> = {
  device: Smartphone,
  job: PlayCircle,
  group: FolderKanban,
  system: Settings,
};

const actionColors: Record<string, string> = {
  device_created: 'text-green-400',
  device_deleted: 'text-red-400',
  device_discovery: 'text-blue-400',
  job_created: 'text-blue-400',
  job_started: 'text-yellow-400',
  job_completed: 'text-green-400',
  job_failed: 'text-red-400',
  job_cancelled: 'text-gray-400',
  job_retried: 'text-yellow-400',
  group_created: 'text-green-400',
  group_deleted: 'text-red-400',
  system_startup: 'text-blue-400',
};

export default function Activity() {
  const [activities, setActivities] = useState<ActivityLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState<string>('all');

  useEffect(() => {
    const fetchActivities = async () => {
      try {
        setLoading(true);
        const params: { entity_type?: string } = {};
        if (filter !== 'all') {
          params.entity_type = filter;
        }
        const response = await getActivities({ ...params, limit: 100 });
        setActivities(response.data);
      } catch (err) {
        console.error('Error fetching activities:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchActivities();
    
    // Refresh every 30 seconds
    const interval = setInterval(fetchActivities, 30000);
    return () => clearInterval(interval);
  }, [filter]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Activity Log</h1>
          <p className="text-gray-400 mt-1">
            Track all system events and changes
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2">
        {['all', 'device', 'job', 'group', 'system'].map((type) => (
          <button
            key={type}
            onClick={() => setFilter(type)}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              filter === type
                ? 'bg-primary-600 text-white'
                : 'bg-gray-800 text-gray-400 hover:text-white'
            }`}
          >
            {type.charAt(0).toUpperCase() + type.slice(1)}
          </button>
        ))}
      </div>

      {/* Activity List */}
      <div className="card">
        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3, 4, 5].map((i) => (
              <div key={i} className="animate-pulse flex gap-4">
                <div className="w-10 h-10 bg-gray-700 rounded-full" />
                <div className="flex-1 space-y-2">
                  <div className="h-4 bg-gray-700 rounded w-3/4" />
                  <div className="h-3 bg-gray-700 rounded w-1/4" />
                </div>
              </div>
            ))}
          </div>
        ) : activities.length > 0 ? (
          <div className="space-y-4">
            {activities.map((activity) => {
              const Icon = entityIcons[activity.entity_type] || ActivityIcon;
              const actionColor = actionColors[activity.action] || 'text-gray-400';

              return (
                <div
                  key={activity.id}
                  className="flex gap-4 p-3 hover:bg-gray-700/50 rounded-lg transition-colors"
                >
                  <div className="w-10 h-10 rounded-full bg-gray-700 flex items-center justify-center flex-shrink-0">
                    <Icon className={`w-5 h-5 ${actionColor}`} />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white">{activity.description}</p>
                    <div className="flex items-center gap-2 mt-1 text-sm">
                      <span className={`${actionColor}`}>
                        {activity.action.replace(/_/g, ' ')}
                      </span>
                      {activity.entity_name && (
                        <>
                          <span className="text-gray-600">•</span>
                          <span className="text-gray-400">
                            {activity.entity_name}
                          </span>
                        </>
                      )}
                    </div>
                  </div>
                  <div className="text-sm text-gray-500 flex-shrink-0">
                    {formatRelativeTime(activity.created_at)}
                  </div>
                </div>
              );
            })}
          </div>
        ) : (
          <div className="text-center py-12 text-gray-400">
            <ActivityIcon className="w-12 h-12 mx-auto mb-3 opacity-50" />
            <p>No activity recorded yet</p>
          </div>
        )}
      </div>
    </div>
  );
}
