import { useParams, Link } from 'react-router-dom';
import {
  ArrowLeft,
  PlayCircle,
  CheckCircle,
  XCircle,
  Loader2,
  RefreshCw,
  StopCircle,
  Clock,
} from 'lucide-react';
import { useJob } from '../hooks/useJobs';
import { formatDate, formatDuration, formatRelativeTime } from '../utils/format';

export default function JobDetail() {
  const { id } = useParams<{ id: string }>();
  const jobId = Number(id);
  const { job, logs, loading, cancel, retry, run } = useJob(jobId);

  if (loading) {
    return (
      <div className="animate-pulse space-y-6">
        <div className="h-8 w-48 bg-gray-700 rounded" />
        <div className="card h-64 bg-gray-700" />
      </div>
    );
  }

  if (!job) {
    return (
      <div className="card text-center py-12">
        <p className="text-red-400">Job not found</p>
        <Link to="/jobs" className="text-primary-400 mt-2 inline-block">
          Back to jobs
        </Link>
      </div>
    );
  }

  const isRunning = job.status === 'running';
  const isPending = job.status === 'pending' || job.status === 'queued';
  const isFailed = job.status === 'failed';

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <Link
          to="/jobs"
          className="p-2 text-gray-400 hover:text-white rounded-lg hover:bg-gray-800"
        >
          <ArrowLeft className="w-5 h-5" />
        </Link>
        <div className="flex-1">
          <h1 className="text-2xl font-bold text-white">{job.name}</h1>
          <p className="text-gray-400">
            {job.job_type.replace('_', ' ').replace(/\b\w/g, (c) => c.toUpperCase())}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {isPending && (
            <button onClick={run} className="btn-primary flex items-center gap-2">
              <PlayCircle className="w-4 h-4" />
              Run Now
            </button>
          )}
          {isRunning && (
            <button onClick={cancel} className="btn-secondary flex items-center gap-2">
              <StopCircle className="w-4 h-4" />
              Cancel
            </button>
          )}
          {isFailed && job.retry_count < job.max_retries && (
            <button onClick={retry} className="btn-primary flex items-center gap-2">
              <RefreshCw className="w-4 h-4" />
              Retry
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Progress */}
          {isRunning && (
            <div className="card">
              <h2 className="text-lg font-medium text-white mb-4">Progress</h2>
              <div className="flex justify-between text-sm text-gray-400 mb-2">
                <span>
                  Step {job.current_step} of {job.total_steps}
                </span>
                <span>{Math.round(job.progress)}%</span>
              </div>
              <div className="h-3 bg-gray-700 rounded-full overflow-hidden">
                <div
                  className="h-full bg-primary-500 transition-all duration-300"
                  style={{ width: `${job.progress}%` }}
                />
              </div>
            </div>
          )}

          {/* Error */}
          {job.error_message && (
            <div className="card border-red-500/50">
              <h2 className="text-lg font-medium text-red-400 mb-2">Error</h2>
              <pre className="text-sm text-red-300 whitespace-pre-wrap font-mono bg-red-500/10 p-3 rounded">
                {job.error_message}
              </pre>
            </div>
          )}

          {/* LLM Summary */}
          {job.llm_summary && (
            <div className="card">
              <h2 className="text-lg font-medium text-white mb-4">AI Summary</h2>
              <div className="prose prose-invert prose-sm max-w-none">
                <pre className="whitespace-pre-wrap font-sans text-gray-300">
                  {job.llm_summary}
                </pre>
              </div>
            </div>
          )}

          {/* Logs */}
          <div className="card">
            <h2 className="text-lg font-medium text-white mb-4">Logs</h2>
            {logs.length > 0 ? (
              <div className="space-y-2 max-h-96 overflow-y-auto">
                {logs.map((log) => (
                  <div
                    key={log.id}
                    className={`flex gap-3 text-sm font-mono ${
                      log.level === 'error'
                        ? 'text-red-400'
                        : log.level === 'warn'
                        ? 'text-yellow-400'
                        : 'text-gray-300'
                    }`}
                  >
                    <span className="text-gray-500 flex-shrink-0">
                      {new Date(log.created_at).toLocaleTimeString()}
                    </span>
                    <span className="uppercase w-12 flex-shrink-0">[{log.level}]</span>
                    <span>{log.message}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-4">No logs yet</p>
            )}
          </div>

          {/* Steps */}
          {job.steps.length > 0 && (
            <div className="card">
              <h2 className="text-lg font-medium text-white mb-4">Steps</h2>
              <div className="space-y-3">
                {job.steps.map((step, index) => (
                  <div
                    key={step.id}
                    className="flex items-center gap-3 p-3 bg-gray-700/50 rounded-lg"
                  >
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center ${
                        step.status === 'completed'
                          ? 'bg-green-500/20 text-green-400'
                          : step.status === 'failed'
                          ? 'bg-red-500/20 text-red-400'
                          : step.status === 'running'
                          ? 'bg-yellow-500/20 text-yellow-400'
                          : 'bg-gray-600 text-gray-400'
                      }`}
                    >
                      {step.status === 'completed' ? (
                        <CheckCircle className="w-4 h-4" />
                      ) : step.status === 'failed' ? (
                        <XCircle className="w-4 h-4" />
                      ) : step.status === 'running' ? (
                        <Loader2 className="w-4 h-4 animate-spin" />
                      ) : (
                        <span className="text-sm">{index + 1}</span>
                      )}
                    </div>
                    <div className="flex-1">
                      <p className="text-white font-medium">{step.name}</p>
                      <p className="text-sm text-gray-400">{step.step_type}</p>
                    </div>
                    <span
                      className={`text-xs px-2 py-1 rounded ${
                        step.status === 'completed'
                          ? 'bg-green-500/20 text-green-400'
                          : step.status === 'failed'
                          ? 'bg-red-500/20 text-red-400'
                          : step.status === 'running'
                          ? 'bg-yellow-500/20 text-yellow-400'
                          : 'bg-gray-600 text-gray-400'
                      }`}
                    >
                      {step.status}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Status */}
          <div className="card">
            <h2 className="text-lg font-medium text-white mb-4">Details</h2>
            <div className="space-y-4">
              <div>
                <label className="text-sm text-gray-400">Status</label>
                <p
                  className={`font-medium ${
                    job.status === 'completed'
                      ? 'text-green-400'
                      : job.status === 'failed'
                      ? 'text-red-400'
                      : job.status === 'running'
                      ? 'text-yellow-400'
                      : 'text-gray-300'
                  }`}
                >
                  {job.status.charAt(0).toUpperCase() + job.status.slice(1)}
                </p>
              </div>
              <div>
                <label className="text-sm text-gray-400">Priority</label>
                <p className="text-white">{job.priority}</p>
              </div>
              <div>
                <label className="text-sm text-gray-400">Created</label>
                <p className="text-white">{formatRelativeTime(job.created_at)}</p>
              </div>
              {job.started_at && (
                <div>
                  <label className="text-sm text-gray-400">Started</label>
                  <p className="text-white">{formatDate(job.started_at)}</p>
                </div>
              )}
              {job.completed_at && (
                <div>
                  <label className="text-sm text-gray-400">Completed</label>
                  <p className="text-white">{formatDate(job.completed_at)}</p>
                </div>
              )}
              {job.duration_seconds && (
                <div>
                  <label className="text-sm text-gray-400">Duration</label>
                  <p className="text-white">{formatDuration(job.duration_seconds)}</p>
                </div>
              )}
              <div>
                <label className="text-sm text-gray-400">Retries</label>
                <p className="text-white">
                  {job.retry_count} / {job.max_retries}
                </p>
              </div>
              {job.device_id && (
                <div>
                  <label className="text-sm text-gray-400">Device</label>
                  <Link
                    to={`/devices/${job.device_id}`}
                    className="text-primary-400 hover:text-primary-300 block"
                  >
                    Device #{job.device_id}
                  </Link>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
