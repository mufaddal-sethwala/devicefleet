export type DeviceStatus = 'online' | 'offline' | 'busy' | 'error';
export type DeviceType = 'physical' | 'emulator' | 'simulated';
export type JobStatus = 'pending' | 'queued' | 'running' | 'completed' | 'failed' | 'cancelled' | 'paused';
export type JobType = 'apk_install' | 'run_script' | 'capture_logcat' | 'screenshot' | 'reboot' | 'ui_assertion' | 'custom';

export interface Device {
  id: number;
  serial: string;
  name: string;
  device_type: DeviceType;
  status: DeviceStatus;
  model: string | null;
  manufacturer: string | null;
  android_version: string | null;
  sdk_version: number | null;
  screen_resolution: string | null;
  battery_level: number | null;
  storage_total_gb: number | null;
  storage_free_gb: number | null;
  storage_used_percent: number | null;
  cpu_usage: number | null;
  memory_usage: number | null;
  ip_address: string | null;
  adb_port: number | null;
  avd_name: string | null;
  last_heartbeat: string | null;
  emulator_pid: number | null;
  tags: string | null;
  notes: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  group_ids: number[];
}

export interface DeviceGroup {
  id: number;
  name: string;
  description: string | null;
  color: string;
  icon: string;
  device_count: number;
  device_ids: number[];
  created_at: string;
  updated_at: string;
}

export interface JobStep {
  id: number;
  name: string;
  step_type: string;
  order: number;
  config: Record<string, unknown> | null;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'skipped';
  started_at: string | null;
  completed_at: string | null;
  result: Record<string, unknown> | null;
  error_message: string | null;
}

export interface Job {
  id: number;
  name: string;
  description: string | null;
  job_type: JobType;
  status: JobStatus;
  config: Record<string, unknown> | null;
  device_id: number | null;
  group_id: number | null;
  scheduled_at: string | null;
  started_at: string | null;
  completed_at: string | null;
  priority: number;
  max_retries: number;
  retry_count: number;
  retry_delay_seconds: number;
  timeout_seconds: number;
  result: Record<string, unknown> | null;
  error_message: string | null;
  llm_summary: string | null;
  progress: number;
  current_step: number;
  total_steps: number;
  duration_seconds: number | null;
  is_resumable: boolean;
  steps: JobStep[];
  created_at: string;
  updated_at: string;
}

export interface JobLog {
  id: number;
  job_id: number;
  level: string;
  message: string;
  step_id: number | null;
  metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface ActivityLog {
  id: number;
  action: string;
  entity_type: string;
  entity_id: number | null;
  entity_name: string | null;
  description: string;
  metadata: Record<string, unknown> | null;
  created_at: string;
}

export interface DeviceAnalytics {
  total_devices: number;
  online_devices: number;
  offline_devices: number;
  busy_devices: number;
  error_devices: number;
  physical_devices: number;
  emulators: number;
  simulated_devices: number;
  avg_battery_level: number | null;
  avg_storage_used_percent: number | null;
}

export interface JobAnalytics {
  total_jobs: number;
  pending_jobs: number;
  running_jobs: number;
  completed_jobs: number;
  failed_jobs: number;
  cancelled_jobs: number;
  success_rate: number;
  avg_duration_seconds: number | null;
  jobs_last_24h: number;
  jobs_last_7d: number;
}

export interface Analytics {
  devices: DeviceAnalytics;
  jobs: JobAnalytics;
}
