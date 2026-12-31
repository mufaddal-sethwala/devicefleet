import { useState, useEffect, useCallback } from 'react';
import type { Analytics } from '../types';
import * as api from '../services/api';

export function useAnalytics() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchAnalytics = useCallback(async () => {
    try {
      setLoading(true);
      const response = await api.getAnalytics();
      setAnalytics(response.data);
      setError(null);
    } catch (err) {
      setError('Failed to fetch analytics');
      console.error('Error fetching analytics:', err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAnalytics();
    
    // Refresh analytics every 30 seconds
    const interval = setInterval(fetchAnalytics, 30000);
    
    return () => clearInterval(interval);
  }, [fetchAnalytics]);

  return {
    analytics,
    loading,
    error,
    refresh: fetchAnalytics,
  };
}

export function useHourlyActivity(hours: number = 24) {
  const [activity, setActivity] = useState<Array<{ hour: string; count: number }>>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchActivity = async () => {
      try {
        setLoading(true);
        const response = await api.getHourlyActivity(hours);
        setActivity(response.data);
      } catch (err) {
        console.error('Error fetching hourly activity:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchActivity();
  }, [hours]);

  return { activity, loading };
}
