import { useState } from 'react';
import { X } from 'lucide-react';
import type { Device, JobType } from '../types';
import { createJob } from '../services/api';

interface JobBuilderProps {
  devices: Device[];
  onClose: () => void;
  onCreated: () => void;
}

const jobTypes: { value: JobType; label: string; description: string }[] = [
  { value: 'screenshot', label: 'Screenshot', description: 'Capture device screen' },
  { value: 'capture_logcat', label: 'Capture Logcat', description: 'Get device logs' },
  { value: 'reboot', label: 'Reboot', description: 'Restart the device' },
  { value: 'apk_install', label: 'APK Install', description: 'Install an APK file' },
  { value: 'run_script', label: 'Run Script', description: 'Execute shell command' },
  { value: 'ui_assertion', label: 'UI Assertion', description: 'OCR-based text check' },
];

export default function JobBuilder({ devices, onClose, onCreated }: JobBuilderProps) {
  const [name, setName] = useState('');
  const [jobType, setJobType] = useState<JobType>('screenshot');
  const [deviceId, setDeviceId] = useState<number | ''>('');
  const [config, setConfig] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!name.trim()) {
      setError('Job name is required');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      
      await createJob({
        name,
        job_type: jobType,
        device_id: deviceId || undefined,
        config: Object.keys(config).length > 0 ? config : undefined,
      });
      
      onCreated();
      onClose();
    } catch (err) {
      setError('Failed to create job');
      console.error('Error creating job:', err);
    } finally {
      setLoading(false);
    }
  };

  const renderConfigFields = () => {
    switch (jobType) {
      case 'apk_install':
        return (
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              APK Path
            </label>
            <input
              type="text"
              value={config.apk_path || ''}
              onChange={(e) => setConfig({ ...config, apk_path: e.target.value })}
              className="input w-full"
              placeholder="/path/to/app.apk"
            />
          </div>
        );
      
      case 'run_script':
        return (
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Shell Command
            </label>
            <textarea
              value={config.script || ''}
              onChange={(e) => setConfig({ ...config, script: e.target.value })}
              className="input w-full h-24 resize-none"
              placeholder="pm list packages"
            />
          </div>
        );
      
      case 'capture_logcat':
        return (
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Lines to capture
            </label>
            <input
              type="number"
              value={config.lines || '1000'}
              onChange={(e) => setConfig({ ...config, lines: e.target.value })}
              className="input w-full"
              min="100"
              max="10000"
            />
          </div>
        );
      
      case 'ui_assertion':
        return (
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Expected Text
            </label>
            <input
              type="text"
              value={config.expected_text || ''}
              onChange={(e) => setConfig({ ...config, expected_text: e.target.value })}
              className="input w-full"
              placeholder="Text to find on screen"
            />
          </div>
        );
      
      case 'reboot':
        return (
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Reboot Mode
            </label>
            <select
              value={config.mode || 'normal'}
              onChange={(e) => setConfig({ ...config, mode: e.target.value })}
              className="input w-full"
            >
              <option value="normal">Normal</option>
              <option value="recovery">Recovery</option>
              <option value="bootloader">Bootloader</option>
            </select>
          </div>
        );
      
      default:
        return null;
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-gray-900/80 backdrop-blur-sm">
      <div className="w-full max-w-lg bg-gray-800 rounded-xl border border-gray-700 shadow-xl">
        <div className="flex items-center justify-between p-4 border-b border-gray-700">
          <h2 className="text-lg font-semibold text-white">Create Job</h2>
          <button
            onClick={onClose}
            className="p-1 text-gray-400 hover:text-white rounded"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-4 space-y-4">
          {error && (
            <div className="p-3 bg-red-500/20 border border-red-500/30 rounded-lg text-red-400 text-sm">
              {error}
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Job Name
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="input w-full"
              placeholder="My Test Job"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Job Type
            </label>
            <div className="grid grid-cols-2 gap-2">
              {jobTypes.map((type) => (
                <button
                  key={type.value}
                  type="button"
                  onClick={() => {
                    setJobType(type.value);
                    setConfig({});
                  }}
                  className={`p-3 rounded-lg border text-left transition-colors ${
                    jobType === type.value
                      ? 'border-primary-500 bg-primary-500/20 text-white'
                      : 'border-gray-600 hover:border-gray-500 text-gray-300'
                  }`}
                >
                  <div className="font-medium text-sm">{type.label}</div>
                  <div className="text-xs text-gray-400">{type.description}</div>
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Target Device
            </label>
            <select
              value={deviceId}
              onChange={(e) => setDeviceId(e.target.value ? Number(e.target.value) : '')}
              className="input w-full"
            >
              <option value="">Select a device (optional)</option>
              {devices
                .filter((d) => d.status === 'online')
                .map((device) => (
                  <option key={device.id} value={device.id}>
                    {device.name} ({device.serial})
                  </option>
                ))}
            </select>
          </div>

          {renderConfigFields()}

          <div className="flex justify-end gap-3 pt-4">
            <button
              type="button"
              onClick={onClose}
              className="btn-secondary"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading}
              className="btn-primary"
            >
              {loading ? 'Creating...' : 'Create Job'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
