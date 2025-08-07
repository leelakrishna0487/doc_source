import { useEffect, useCallback, useRef } from 'react';
import { wsService } from '@/services/websocket';
import { useAppStore } from '@/store/app-store';
import type { ExecutionProgress } from '@/types/job';

// Hook for WebSocket connection status
export function useWebSocketConnection() {
  const setConnectionStatus = useAppStore((state) => state.setConnectionStatus);
  
  useEffect(() => {
    const unsubscribe = wsService.onConnectionStatusChange((status) => {
      setConnectionStatus(status);
    });
    
    return unsubscribe;
  }, [setConnectionStatus]);
  
  return {
    isConnected: wsService.isConnected,
    connectionState: wsService.connectionState,
    connect: () => wsService.connect(),
    disconnect: () => wsService.disconnect(),
    stats: wsService.getStats(),
  };
}

// Hook for subscribing to WebSocket events
export function useWebSocketSubscription<T = any>(
  channel: string,
  callback: (data: T) => void,
  enabled: boolean = true
) {
  const callbackRef = useRef(callback);
  callbackRef.current = callback;
  
  useEffect(() => {
    if (!enabled) return;
    
    const wrappedCallback = (data: T) => {
      callbackRef.current(data);
    };
    
    const unsubscribe = wsService.subscribe(channel, wrappedCallback);
    
    return unsubscribe;
  }, [channel, enabled]);
}

// Hook for job-specific WebSocket updates
export function useJobWebSocket(jobId: string, enabled: boolean = true) {
  const addNotification = useAppStore((state) => state.addNotification);
  
  const handleJobUpdate = useCallback((update: any) => {
    console.log('Job update received:', update);
    
    // Handle different types of job updates
    switch (update.type) {
      case 'status_change':
        addNotification({
          type: 'info',
          title: 'Job Status Updated',
          message: `Job status changed to ${update.status}`,
        });
        break;
      case 'error':
        addNotification({
          type: 'error',
          title: 'Job Error',
          message: update.message || 'An error occurred with the job',
        });
        break;
      case 'completed':
        addNotification({
          type: 'success',
          title: 'Job Completed',
          message: `Job completed successfully`,
        });
        break;
    }
  }, [addNotification]);
  
  useWebSocketSubscription(`job:${jobId}`, handleJobUpdate, enabled && !!jobId);
  
  // Request job updates when enabled
  useEffect(() => {
    if (enabled && jobId && wsService.isConnected) {
      wsService.requestJobUpdates(jobId);
    }
  }, [jobId, enabled, wsService.isConnected]);
}

// Hook for execution progress WebSocket updates
export function useExecutionWebSocket(executionId: string, enabled: boolean = true) {
  const updateExecutionProgress = useAppStore((state) => state.updateExecutionProgress);
  const removeExecutionProgress = useAppStore((state) => state.removeExecutionProgress);
  const addNotification = useAppStore((state) => state.addNotification);
  
  const handleExecutionUpdate = useCallback((progress: ExecutionProgress & { status?: string }) => {
    console.log('Execution progress received:', progress);
    
    // Update progress in store
    updateExecutionProgress(executionId, progress);
    
    // Handle completion or failure
    if (progress.status === 'completed') {
      addNotification({
        type: 'success',
        title: 'Execution Completed',
        message: `Execution completed successfully. Processed ${progress.urls_processed} URLs.`,
      });
      // Remove from active executions after a delay
      setTimeout(() => {
        removeExecutionProgress(executionId);
      }, 5000);
    } else if (progress.status === 'failed') {
      addNotification({
        type: 'error',
        title: 'Execution Failed',
        message: 'Execution failed. Check the logs for details.',
      });
      // Remove from active executions after a delay
      setTimeout(() => {
        removeExecutionProgress(executionId);
      }, 5000);
    }
  }, [executionId, updateExecutionProgress, removeExecutionProgress, addNotification]);
  
  useWebSocketSubscription(`execution:${executionId}`, handleExecutionUpdate, enabled && !!executionId);
  
  // Request execution updates when enabled
  useEffect(() => {
    if (enabled && executionId && wsService.isConnected) {
      wsService.requestExecutionUpdates(executionId);
    }
  }, [executionId, enabled, wsService.isConnected]);
  
  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (executionId) {
        removeExecutionProgress(executionId);
      }
    };
  }, [executionId, removeExecutionProgress]);
}

// Hook for system-wide WebSocket events
export function useSystemWebSocket(enabled: boolean = true) {
  const addNotification = useAppStore((state) => state.addNotification);
  
  const handleSystemEvent = useCallback((event: any) => {
    console.log('System event received:', event);
    
    switch (event.type) {
      case 'system_maintenance':
        addNotification({
          type: 'warning',
          title: 'System Maintenance',
          message: event.message || 'System maintenance is scheduled',
        });
        break;
      case 'system_error':
        addNotification({
          type: 'error',
          title: 'System Error',
          message: event.message || 'A system error occurred',
        });
        break;
      case 'system_update':
        addNotification({
          type: 'info',
          title: 'System Update',
          message: event.message || 'System has been updated',
        });
        break;
    }
  }, [addNotification]);
  
  useWebSocketSubscription('system', handleSystemEvent, enabled);
}

// Hook for notification WebSocket events
export function useNotificationWebSocket(enabled: boolean = true) {
  const addNotification = useAppStore((state) => state.addNotification);
  
  const handleNotification = useCallback((notification: any) => {
    addNotification({
      type: notification.type || 'info',
      title: notification.title || 'Notification',
      message: notification.message,
    });
  }, [addNotification]);
  
  useWebSocketSubscription('notification', handleNotification, enabled);
}

// Hook for multiple job status updates
export function useJobStatusWebSocket(enabled: boolean = true) {
  const addNotification = useAppStore((state) => state.addNotification);
  
  const handleJobStatus = useCallback((statusUpdate: any) => {
    console.log('Job status update received:', statusUpdate);
    
    // This could trigger React Query cache invalidation
    // or update global state as needed
    
    if (statusUpdate.notify) {
      addNotification({
        type: statusUpdate.type || 'info',
        title: 'Job Status Update',
        message: statusUpdate.message,
      });
    }
  }, [addNotification]);
  
  useWebSocketSubscription('job_status', handleJobStatus, enabled);
}

// Composite hook for all WebSocket functionality
export function useWebSocket(options: {
  jobId?: string;
  executionId?: string;
  enableSystem?: boolean;
  enableNotifications?: boolean;
  enableJobStatus?: boolean;
} = {}) {
  const {
    jobId,
    executionId,
    enableSystem = true,
    enableNotifications = true,
    enableJobStatus = true,
  } = options;
  
  // Connection management
  const connection = useWebSocketConnection();
  
  // Job-specific subscriptions
  useJobWebSocket(jobId || '', !!jobId);
  useExecutionWebSocket(executionId || '', !!executionId);
  
  // System-wide subscriptions
  useSystemWebSocket(enableSystem);
  useNotificationWebSocket(enableNotifications);
  useJobStatusWebSocket(enableJobStatus);
  
  return {
    connection,
    subscribe: wsService.subscribe.bind(wsService),
    send: wsService.send.bind(wsService),
  };
}