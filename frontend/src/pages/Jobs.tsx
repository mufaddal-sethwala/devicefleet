import { useState } from 'react';
import { Plus, Filter } from 'lucide-react';
import JobCard from '../components/JobCard';
import JobBuilder from '../components/JobBuilder';
import { useJobs } from '../hooks/useJobs';
import { useDevices } from '../hooks/useDevices';
import type { JobStatus } from '../types';

export default function Jobs() {
  const { jobs, loading, refresh } = useJobs();
  const { devices } = useDevices();
  const [showJobBuilder, setShowJobBuilder] = useState(false);
  const [statusFilter, setStatusFilter] = useState<JobStatus | 'all'>('all');

  const filteredJobs = jobs.filter(
    (j) => statusFilter === 'all' || j.status === statusFilter
  );

  const statusCounts = {
    all: jobs.length,
    pending: jobs.filter((j) => j.status === 'pending').length,
    queued: jobs.filter((j) => j.status === 'queued').length,
    running: jobs.filter((j) => j.status === 'running').length,
    completed: jobs.filter((j) => j.status === 'completed').length,
    failed: jobs.filter((j) => j.status === 'failed').length,
    cancelled: jobs.filter((j) => j.status === 'cancelled').length,
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Jobs</h1>
          <p className="text-gray-400 mt-1">
            Manage and monitor job execution
          </p>
        </div>
        <button
          onClick={() => setShowJobBuilder(true)}
          className="btn-primary flex items-center gap-2"
        >
          <Plus className="w-4 h-4" />
          New Job
        </button>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2 overflow-x-auto pb-2">
        <Filter className="w-4 h-4 text-gray-400 flex-shrink-0" />
        <div className="flex items-center gap-1 bg-gray-800 rounded-lg p-1">
          {(
            ['all', 'running', 'pending', 'queued', 'completed', 'failed', 'cancelled'] as const
          ).map((status) => (
            <button
              key={status}
              onClick={() => setStatusFilter(status)}
              className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors whitespace-nowrap ${
                statusFilter === status
                  ? 'bg-primary-600 text-white'
                  : 'text-gray-400 hover:text-white'
              }`}
            >
              {status.charAt(0).toUpperCase() + status.slice(1)}
              {statusCounts[status] > 0 && (
                <span className="ml-1 text-xs opacity-70">
                  ({statusCounts[status]})
                </span>
              )}
            </button>
          ))}
        </div>
      </div>

      {/* Jobs List */}
      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="card animate-pulse">
              <div className="h-24 bg-gray-700 rounded" />
            </div>
          ))}
        </div>
      ) : filteredJobs.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {filteredJobs.map((job) => (
            <JobCard key={job.id} job={job} />
          ))}
        </div>
      ) : (
        <div className="card text-center py-12 text-gray-400">
          <p>No jobs found</p>
          <button
            onClick={() => setShowJobBuilder(true)}
            className="mt-2 text-primary-400 hover:text-primary-300"
          >
            Create a new job
          </button>
        </div>
      )}

      {showJobBuilder && (
        <JobBuilder
          devices={devices}
          onClose={() => setShowJobBuilder(false)}
          onCreated={refresh}
        />
      )}
    </div>
  );
}
