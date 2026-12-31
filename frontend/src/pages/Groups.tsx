import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Plus, FolderKanban, Users, Trash2 } from 'lucide-react';
import type { DeviceGroup } from '../types';
import { getGroups, deleteGroup } from '../services/api';

export default function Groups() {
  const [groups, setGroups] = useState<DeviceGroup[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchGroups = async () => {
    try {
      setLoading(true);
      const response = await getGroups();
      setGroups(response.data);
    } catch (err) {
      console.error('Error fetching groups:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchGroups();
  }, []);

  const handleDelete = async (id: number) => {
    if (!confirm('Are you sure you want to delete this group?')) return;
    
    try {
      await deleteGroup(id);
      setGroups((prev) => prev.filter((g) => g.id !== id));
    } catch (err) {
      console.error('Error deleting group:', err);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Device Groups</h1>
          <p className="text-gray-400 mt-1">
            Organize devices for batch operations
          </p>
        </div>
        <button className="btn-primary flex items-center gap-2">
          <Plus className="w-4 h-4" />
          New Group
        </button>
      </div>

      {/* Groups Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="card animate-pulse">
              <div className="h-24 bg-gray-700 rounded" />
            </div>
          ))}
        </div>
      ) : groups.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {groups.map((group) => (
            <div
              key={group.id}
              className="card hover:border-primary-500/50 transition-colors"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div
                    className="w-10 h-10 rounded-lg flex items-center justify-center"
                    style={{ backgroundColor: `${group.color}20` }}
                  >
                    <FolderKanban
                      className="w-5 h-5"
                      style={{ color: group.color }}
                    />
                  </div>
                  <div>
                    <h3 className="font-medium text-white">{group.name}</h3>
                    {group.description && (
                      <p className="text-sm text-gray-400 truncate max-w-[200px]">
                        {group.description}
                      </p>
                    )}
                  </div>
                </div>
                <button
                  onClick={() => handleDelete(group.id)}
                  className="p-1 text-gray-400 hover:text-red-400 rounded"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>

              <div className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-2 text-gray-400">
                  <Users className="w-4 h-4" />
                  <span>{group.device_count} devices</span>
                </div>
                <Link
                  to={`/groups/${group.id}`}
                  className="text-primary-400 hover:text-primary-300"
                >
                  View details
                </Link>
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div className="card text-center py-12 text-gray-400">
          <FolderKanban className="w-12 h-12 mx-auto mb-3 opacity-50" />
          <p>No device groups yet</p>
          <p className="text-sm mt-1">
            Create groups to organize devices for batch operations
          </p>
        </div>
      )}
    </div>
  );
}
