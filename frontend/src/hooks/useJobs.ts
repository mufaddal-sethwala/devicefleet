import { useState, useEffect, useCallback } from 'react';
import type { Job, JobLog } from '../types';
import * as api from '../services/api';
import { socketService } from '../services/socket';

export function useJobs(params?: { status?: string; device_id?: number }) {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchJobs = useCallback(async () => {
    try {
      setLoading(true);
      const response = await api.getJobs(params);
      setJobs(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch jobs');
      console.error('Error fetching jobs:', err);
    } finally {
      setLoading(false);
    }
  }, [params?.status, params?.device_id]);

  useEffect(() => {
    fetchJobs();

    const unsubscribe = socketService.on('job_update', (data) => {
      const updatedJob = data as Job;
      setJobs((prev) =>
        prev.map((j) => (j.id === updatedJob.id ? updatedJob : j))
      );
    });

    return () => {
      unsubscribe();
    };
  }, [fetchJobs]);

  return {
    jobs,
    loading,
    error,
    refresh: fetchJobs,
  };
}

export function useJob(id: number) {
  const [job, setJob] = useState<Job | null>(null);
  const [logs, setLogs] = useState<JobLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchJob = useCallback(async () => {
    try {
      setLoading(true);
      const [jobResponse, logsResponse] = await Promise.all([
        api.getJob(id),
        api.getJobLogs(id),
      ]);
      setJob(jobResponse.data);
      setLogs(logsResponse.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch job');
      console.error('Error fetching job:', err);
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    fetchJob();

    socketService.subscribeToJob(id);
    const unsubscribe = socketService.on('job_update', (data) => {
      const updatedJob = data as Job;
      if (updatedJob.id === id) {
        setJob(updatedJob);
      }
    });

    return () => {
      unsubscribe();
    };
  }, [id, fetchJob]);

  const cancel = useCallback(async () => {
    try {
      const response = await api.cancelJob(id);
      setJob(response.data);
    } catch (err) {
      console.error('Error cancelling job:', err);
    }
  }, [id]);

  const retry = useCallback(async () => {
    try {
      const response = await api.retryJob(id);
      setJob(response.data);
    } catch (err) {
      console.error('Error retrying job:', err);
    }
  }, [id]);

  const run = useCallback(async () => {
    try {
      const response = await api.runJob(id);
      setJob(response.data);
    } catch (err) {
      console.error('Error running job:', err);
    }
  }, [id]);

  return {
    job,
    logs,
    loading,
    error,
    refresh: fetchJob,
    cancel,
    retry,
    run,
  };
}
