import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '@/services/api';
import { queryKeys } from '@/lib/react-query';
import { useAppStore } from '@/store/app-store';
import type { JobExecution } from '@/types/job';
import type { DateRange } from '@/types/api';

// Hook for fetching a single job by ID
export function useJob(jobId: string) {
  return useQuery({
    queryKey: queryKeys.job(jobId),
    queryFn: () => apiService.getJob(jobId),
    enabled: !!jobId,
    staleTime: 1 * 60 * 1000, // 1 minute for individual job
    retry: (failureCount, error: any) => {
      // Don't retry on 404 errors
      if (error?.status === 404) return false;
      return failureCount < 3;
    },
  });
}

// Hook for fetching job executions
export function useJobExecutions(jobId: string, enabled: boolean = true) {
  return useQuery({
    queryKey: queryKeys.jobExecutions(jobId),
    queryFn: async () => {
      const response = await apiService.getJobExecutions(jobId);
      return response.items; // Extract items from paginated response
    },
    enabled: !!jobId && enabled,
    staleTime: 30 * 1000, // 30 seconds for executions
    refetchInterval: (query) => {
      // Auto-refetch if there are running executions
      const executions = query.state.data as JobExecution[] | undefined;
      const hasRunningExecution = executions?.some(
        (execution: JobExecution) => execution.status === 'running'
      );
      return hasRunningExecution ? 5000 : false; // 5 seconds if running
    },
  });
}

// Hook for fetching a single execution
export function useExecution(executionId: string, jobId: string) {
  return useQuery({
    queryKey: queryKeys.execution(executionId),
    queryFn: () => apiService.getJobExecution(jobId, executionId),
    enabled: !!executionId && !!jobId,
    staleTime: 10 * 1000, // 10 seconds for execution details
    refetchInterval: (query) => {
      // Auto-refetch if execution is running
      const execution = query.state.data as JobExecution | undefined;
      return execution?.status === 'running' ? 2000 : false; // 2 seconds if running
    },
  });
}

// Hook for stopping a job execution
export function useStopExecution() {
  const queryClient = useQueryClient();
  const addNotification = useAppStore((state) => state.addNotification);
  
  return useMutation({
    mutationFn: ({ jobId }: { jobId: string; executionId: string }) => 
      apiService.stopJob(jobId),
    onSuccess: (_, { executionId }) => {
      // Invalidate execution data
      queryClient.invalidateQueries({ queryKey: queryKeys.execution(executionId) });
      
      // Find and invalidate related job executions
      queryClient.invalidateQueries({ 
        predicate: (query) => {
          return query.queryKey[0] === 'jobs' && 
                 query.queryKey[1] === 'executions';
        }
      });
      
      addNotification({
        type: 'success',
        title: 'Execution Stopped',
        message: 'Job execution has been stopped successfully.',
      });
    },
    onError: (error: any) => {
      addNotification({
        type: 'error',
        title: 'Failed to Stop Execution',
        message: error.message || 'An error occurred while stopping the execution.',
      });
    },
  });
}

// Hook for job analytics
export function useJobAnalytics(jobId: string, dateRange?: DateRange) {
  return useQuery({
    queryKey: queryKeys.analytics(jobId, dateRange ? `${dateRange.start_date},${dateRange.end_date}` : undefined),
    queryFn: () => apiService.getJobAnalytics(jobId, dateRange),
    enabled: !!jobId,
    staleTime: 5 * 60 * 1000, // 5 minutes for analytics
  });
}

// Hook for system analytics
export function useSystemAnalytics(dateRange?: DateRange) {
  return useQuery({
    queryKey: queryKeys.systemAnalytics(dateRange ? `${dateRange.start_date},${dateRange.end_date}` : undefined),
    queryFn: () => apiService.getSystemAnalytics(dateRange),
    staleTime: 5 * 60 * 1000, // 5 minutes for system analytics
  });
}

// Hook for job execution history with pagination
export function useJobExecutionHistory(
  jobId: string, 
  options?: { 
    page?: number; 
    limit?: number; 
    status?: string;
  },
  enabled: boolean = true
) {
  const { page = 1, limit = 20, status } = options || {};
  
  return useQuery({
    queryKey: [...queryKeys.jobExecutions(jobId), 'paginated', page, limit, status],
    queryFn: async () => {
      // response is PaginatedResponse<JobExecution> due to handleApiResponse
      const response = await apiService.getJobExecutions(jobId);
      // If the backend now returns APIResponse, response is the paginated object
      // Client-side filtering and pagination (if needed)
      let executions = response.items;
      if (status) {
        executions = executions.filter((exec: JobExecution) => exec.status === status);
      }
      const startIndex = (page - 1) * limit;
      const endIndex = startIndex + limit;
      const paginatedData = executions.slice(startIndex, endIndex);
      return {
        items: paginatedData,
        total_count: executions.length,
        page,
        limit,
        has_previous: page > 1,
        has_next: endIndex < executions.length
      };
    },
    enabled: !!jobId && enabled,
    staleTime: 10 * 1000, // 10 seconds for execution history
  });
}

// Hook for job status with real-time updates
export function useJobStatus(jobId: string) {
  const { data: job } = useJob(jobId);
  const { data: executions } = useJobExecutions(jobId);
  const activeExecutions = useAppStore((state) => state.activeExecutions);
  
  // Get the latest execution
  const latestExecution = executions?.[0];
  
  // Check if there's real-time progress data
  const realtimeProgress = latestExecution?.execution_id 
    ? activeExecutions.get(latestExecution.execution_id)
    : undefined;
  
  return {
    job,
    latestExecution,
    realtimeProgress,
    isRunning: job?.status === 'running' || latestExecution?.status === 'running',
    canRun: job?.status === 'pending' || job?.status === 'completed' || job?.status === 'failed',
    canStop: job?.status === 'running' || latestExecution?.status === 'running',
  };
}