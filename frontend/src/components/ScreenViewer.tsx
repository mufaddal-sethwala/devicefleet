import { useState, useEffect, useCallback } from 'react';
import { Maximize2, Camera, RefreshCw, Loader2 } from 'lucide-react';
import { captureScreenshot } from '../services/api';
import { socketService } from '../services/socket';

interface ScreenViewerProps {
  deviceId: number;
  deviceName: string;
  autoRefresh?: boolean;
}

export default function ScreenViewer({
  deviceId,
  deviceName,
  autoRefresh = false,
}: ScreenViewerProps) {
  const [screenshot, setScreenshot] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fullscreen, setFullscreen] = useState(false);

  const capture = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await captureScreenshot(deviceId);
      setScreenshot(`data:image/png;base64,${response.data.image_base64}`);
    } catch (err) {
      setError('Failed to capture screenshot');
      console.error('Screenshot error:', err);
    } finally {
      setLoading(false);
    }
  }, [deviceId]);

  useEffect(() => {
    capture();

    if (autoRefresh) {
      socketService.requestScreenshot(deviceId);
      
      const unsubscribe = socketService.on('screenshot', (data: unknown) => {
        const screenshotData = data as {
          device_serial: string;
          image_base64: string;
        };
        setScreenshot(`data:image/png;base64,${screenshotData.image_base64}`);
      });

      return () => {
        unsubscribe();
      };
    }
  }, [deviceId, autoRefresh, capture]);

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-medium text-white">Live Screen</h3>
        <div className="flex items-center gap-2">
          <button
            onClick={capture}
            disabled={loading}
            className="p-2 text-gray-400 hover:text-white hover:bg-gray-700 rounded-lg transition-colors"
            title="Capture Screenshot"
          >
            {loading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Camera className="w-5 h-5" />
            )}
          </button>
          <button
            onClick={() => setFullscreen(true)}
            className="p-2 text-gray-400 hover:text-white hover:bg-gray-700 rounded-lg transition-colors"
            title="Fullscreen"
          >
            <Maximize2 className="w-5 h-5" />
          </button>
        </div>
      </div>

      <div className="relative aspect-[9/16] max-h-[600px] bg-gray-800 rounded-lg overflow-hidden">
        {loading && !screenshot && (
          <div className="absolute inset-0 flex items-center justify-center">
            <Loader2 className="w-8 h-8 text-primary-500 animate-spin" />
          </div>
        )}
        
        {error && !screenshot && (
          <div className="absolute inset-0 flex flex-col items-center justify-center text-gray-400">
            <RefreshCw className="w-8 h-8 mb-2" />
            <p className="text-sm">{error}</p>
            <button
              onClick={capture}
              className="mt-2 text-primary-400 hover:text-primary-300 text-sm"
            >
              Try again
            </button>
          </div>
        )}
        
        {screenshot && (
          <img
            src={screenshot}
            alt={`${deviceName} screen`}
            className="w-full h-full object-contain"
          />
        )}
      </div>

      {autoRefresh && (
        <div className="mt-2 flex items-center gap-2 text-xs text-gray-500">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
          Live streaming
        </div>
      )}

      {/* Fullscreen modal */}
      {fullscreen && screenshot && (
        <div
          className="fixed inset-0 z-50 bg-black flex items-center justify-center"
          onClick={() => setFullscreen(false)}
        >
          <img
            src={screenshot}
            alt={`${deviceName} screen`}
            className="max-w-full max-h-full object-contain"
          />
          <button
            onClick={() => setFullscreen(false)}
            className="absolute top-4 right-4 p-2 text-white/70 hover:text-white bg-black/50 rounded-lg"
          >
            <Maximize2 className="w-6 h-6" />
          </button>
        </div>
      )}
    </div>
  );
}
