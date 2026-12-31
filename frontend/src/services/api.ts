import axios from 'axios';
import type { Device, DeviceGroup, Job, JobLog, ActivityLog, Analytics } from '../types';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Devices
export const getDevices = () => api.get<Device[]>('/devices');
export const getDevice = (id: number) => api.get<Device>(`/devices/${id}`);
export const discoverDevices = () => api.get<Device[]>('/devices/discover');
export const createDevice = (data: Partial<Device>) => api.post<Device>('/devices', data);
export const updateDevice = (id: number, data: Partial<Device>) => api.patch<Device>(`/devices/${id}`, data);
export const deleteDevice = (id: number) => api.delete(`/devices/${id}`);
export const getDeviceHealth = (id: number) => api.get(`/devices/${id}/health`);
export const captureScreenshot = (id: number) => api.get<{ device_id: number; image_base64: string; format: string }>(`/devices/${id}/screenshot`);
export const deviceHeartbeat = (id: number) => api.post<{ device_id: number; online: boolean }>(`/devices/${id}/heartbeat`);

// Groups
export const getGroups = () => api.get<DeviceGroup[]>('/groups');
export const getGroup = (id: number) => api.get<DeviceGroup>(`/groups/${id}`);
export const createGroup = (data: Partial<DeviceGroup>) => api.post<DeviceGroup>('/groups', data);
export const updateGroup = (id: number, data: Partial<DeviceGroup>) => api.patch<DeviceGroup>(`/groups/${id}`, data);
export const deleteGroup = (id: number) => api.delete(`/groups/${id}`);
export const getGroupDevices = (id: number) => api.get<Device[]>(`/groups/${id}/devices`);

// Jobs
export const getJobs = (params?: { status?: string; device_id?: number }) => api.get<Job[]>('/jobs', { params });
export const getJob = (id: number) => api.get<Job>(`/jobs/${id}`);
export const createJob = (data: Partial<Job>) => api.post<Job>('/jobs', data);
export const updateJob = (id: number, data: Partial<Job>) => api.patch<Job>(`/jobs/${id}`, data);
export const deleteJob = (id: number) => api.delete(`/jobs/${id}`);
export const cancelJob = (id: number) => api.post<Job>(`/jobs/${id}/cancel`);
export const retryJob = (id: number) => api.post<Job>(`/jobs/${id}/retry`);
export const runJob = (id: number) => api.post<Job>(`/jobs/${id}/run`);
export const getJobLogs = (id: number) => api.get<JobLog[]>(`/jobs/${id}/logs`);
export const getJobSummary = (id: number) => api.get<{ job_id: number; summary: string }>(`/jobs/${id}/summary`);

// Analytics
export const getAnalytics = () => api.get<Analytics>('/analytics');
export const getDeviceAnalytics = () => api.get('/analytics/devices');
export const getJobAnalytics = () => api.get('/analytics/jobs');
export const getActivityCounts = (hours?: number) => api.get('/analytics/activity/counts', { params: { hours } });
export const getHourlyActivity = (hours?: number) => api.get('/analytics/activity/hourly', { params: { hours } });

// Activity
export const getActivities = (params?: { limit?: number; entity_type?: string; action?: string }) =>
  api.get<ActivityLog[]>('/activity', { params });
export const getEntityActivities = (entityType: string, entityId: number) =>
  api.get<ActivityLog[]>(`/activity/${entityType}/${entityId}`);

export default api;
