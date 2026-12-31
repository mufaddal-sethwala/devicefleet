import { Link } from 'react-router-dom';
import {
  PlayCircle,
  CheckCircle,
  XCircle,
  Clock,
  Loader2,
  PauseCircle,
  AlertCircle,
  RefreshCw,
} from 'lucide-react';
import clsx from 'clsx';
import type { Job } from '../types';
import { formatRelativeTime, formatDuration } from '../utils/format';

interface JobCardProps {
  job: Job;
  showDevice?: boolean;
}

const statusConfig = {
  pending: { color: 'badge-gray', label: 'Pending', icon: Clock },
  queued: { color: 'badge-blue', label: 'Queued', icon: Clock },
  running: { color: 'badge-yellow', label: 'Running', icon: Loader2, animate: true },
  completed: { color: 'badge-green', label: 'Completed', icon: CheckCircle },
  failed: { color: 'badge-red', label: 'Failed', icon: XCircle },
  cancelled: { color: 'badge-gray', label: 'Cancelled', icon: AlertCircle },
  paused: { color: 'badge-yellow', label: 'Paused', icon: PauseCircle },
};

const typeLabels: Record<string, string> = {
  apk_install: 'APK Install',
  run_script: 'Run Script',
  capture_logcat: 'Capture Logcat',
  screenshot: 'Screenshot',
  reboot: 'Reboot',
  ui_assertion: 'UI Assertion',
  custom: 'Custom',
};

export default function JobCard({ job, showDevice = true }: JobCardProps) {
  const status = statusConfig[job.status];
  const StatusIcon = status.icon;

  return (
    <Link
      to={`/jobs/${job.id}`}
      className="card hover:border-primary-500/50 transition-colors cursor-pointer block"
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-lg bg-primary-500/20 flex items-center justify-center">
            <PlayCircle className="w-5 h-5 text-primary-400" />
          </div>
          <div>
            <h3 className="font-medium text-white">{job.name}</h3>
            <p className="text-sm text-gray-400">{typeLabels[job.job_type]}</p>
          </div>
        </div>
        
        <span className={status.color}>
          <StatusIcon
            className={clsx('w-3 h-3 mr-1', status.animate && 'animate-spin')}
          />
          {status.label}
        </span>
      </div>

      {job.status === 'running' && (
        <div className="mb-3">
          <div className="flex justify-between text-sm text-gray-400 mb-1">
            <span>Progress</span>
            <span>{Math.round(job.progress)}%</span>
          </div>
          <div className="h-2 bg-gray-700 rounded-full overflow-hidden">
            <div
              className="h-full bg-primary-500 transition-all duration-300"
              style={{ width: `${job.progress}%` }}
            />
          </div>
          {job.total_steps > 1 && (
            <div className="mt-1 text-xs text-gray-500">
              Step {job.current_step} of {job.total_steps}
            </div>
          )}
        </div>
      )}

      {job.status === 'failed' && job.error_message && (
        <div className="mb-3 p-2 bg-red-500/10 border border-red-500/30 rounded text-sm text-red-400 truncate">
          {job.error_message}
        </div>
      )}

      <div className="flex items-center justify-between text-sm text-gray-400">
        <div className="flex items-center gap-4">
          {job.retry_count > 0 && (
            <span className="flex items-center gap-1">
              <RefreshCw className="w-3 h-3" />
              Retry {job.retry_count}/{job.max_retries}
            </span>
          )}
          
          {job.duration_seconds && (
            <span>{formatDuration(job.duration_seconds)}</span>
          )}
        </div>
        
        <span>{formatRelativeTime(job.created_at)}</span>
      </div>

      {showDevice && job.device_id && (
        <div className="mt-3 pt-3 border-t border-gray-700/50 text-sm text-gray-400">
          Device #{job.device_id}
        </div>
      )}
    </Link>
  );
}
