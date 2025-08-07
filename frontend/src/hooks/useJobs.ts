import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { apiService } from '@/services/api';
import { queryKeys } from '@/lib/react-query';
import { useAppStore } from '@/store/app-store';
import type { Job } from '@/types/job';
import type { JobFilters } from '@/types/api';
import type { JobConfigFormData } from '@/types/forms';

// Hook for fetching all jobs with optional filters
export function useJobs(filters?: JobFilters) {
  return useQuery({
    queryKey: [...queryKeys.jobs(), JSON.stringify(filters)], // Include filters in query key
    queryFn: async () => {
      try {
        console.log('🔍 useJobs: Fetching jobs with filters:', filters);
        const response = await apiService.getJobs(filters);
        console.log('✅ useJobs: Received response:', response);
        
        // Check if response has the expected structure
        if (!response || typeof response !== 'object') {
          console.error('❌ useJobs: Invalid response format:', response);
          throw new Error('Invalid response format: expected object');
        }
        
        if (!Array.isArray(response.items)) {
          console.error('❌ useJobs: Response does not have items array:', response);
          throw new Error('Invalid response format: expected items array');
        }
        
        console.log('✅ useJobs: Successfully extracted items:', response.items.length, 'jobs');
        return response.items; // Extract items from paginated response
      } catch (error) {
        console.error('❌ useJobs: Error fetching jobs:', error);
        throw error;
      }
    },
    staleTime: 0, // Always fetch fresh data for debugging
    cacheTime: 0, // Don't cache for debugging
    retry: 3, // Retry failed requests
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000), // Exponential backoff
    refetchOnMount: true, // Always refetch when component mounts
    refetchOnWindowFocus: true, // Refetch when window gains focus
    select: (data: Job[]) => {
      console.log('🔍 useJobs: Applying client-side filters to', data.length, 'jobs');
      
      // Apply client-side filtering if needed
      if (!filters) return data;
      
      let filteredData = data;
      
      if (filters.status && filters.status.length > 0) {
        filteredData = filteredData.filter(job => filters.status!.includes(job.status));
        console.log('🔍 useJobs: After status filter:', filteredData.length, 'jobs');
      }
      
      if (filters.job_type && filters.job_type.length > 0) {
        filteredData = filteredData.filter(job => filters.job_type!.includes(job.job_type));
        console.log('🔍 useJobs: After job_type filter:', filteredData.length, 'jobs');
      }
      
      if (filters.search) {
        const searchLower = filters.search.toLowerCase();
        filteredData = filteredData.filter(job => 
          job.job_name.toLowerCase().includes(searchLower) ||
          job.description?.toLowerCase().includes(searchLower)
        );
        console.log('🔍 useJobs: After search filter:', filteredData.length, 'jobs');
      }
      
      console.log('✅ useJobs: Final filtered data:', filteredData.length, 'jobs');
      return filteredData;
    },
  });
}

// Hook for creating a new job
export function useCreateJob() {
  const queryClient = useQueryClient();
  const addNotification = useAppStore((state) => state.addNotification);
  
  return useMutation({
    mutationFn: (jobConfig: JobConfigFormData) => apiService.createJob(jobConfig),
    onSuccess: (newJob: Job) => {
      // Invalidate and refetch jobs list
      queryClient.invalidateQueries({ queryKey: queryKeys.jobs() });
      
      // Add the new job to the cache optimistically
      queryClient.setQueryData(queryKeys.job(newJob.job_id), newJob);
      
      addNotification({
        type: 'success',
        title: 'Job Created',
        message: `Job "${newJob.job_name}" has been created successfully.`,
      });
    },
    onError: (error: any) => {
      addNotification({
        type: 'error',
        title: 'Failed to Create Job',
        message: error.message || 'An error occurred while creating the job.',
      });
    },
  });
}

// Hook for updating an existing job
export function useUpdateJob() {
  const queryClient = useQueryClient();
  const addNotification = useAppStore((state) => state.addNotification);
  
  return useMutation({
    mutationFn: ({ id, config }: { id: string; config: Partial<JobConfigFormData> }) => 
      apiService.updateJob(id, config),
    onSuccess: (updatedJob: Job) => {
      // Update the specific job in cache
      queryClient.setQueryData(queryKeys.job(updatedJob.job_id), updatedJob);
      
      // Invalidate jobs list to reflect changes
      queryClient.invalidateQueries({ queryKey: queryKeys.jobs() });
      
      addNotification({
        type: 'success',
        title: 'Job Updated',
        message: `Job "${updatedJob.job_name}" has been updated successfully.`,
      });
    },
    onError: (error: any) => {
      addNotification({
        type: 'error',
        title: 'Failed to Update Job',
        message: error.message || 'An error occurred while updating the job.',
      });
    },
  });
}

// Hook for deleting a job
export function useDeleteJob() {
  const queryClient = useQueryClient();
  const addNotification = useAppStore((state) => state.addNotification);
  
  return useMutation({
    mutationFn: (jobId: string) => apiService.deleteJob(jobId),
    onSuccess: (_, jobId) => {
      // Remove job from cache
      queryClient.removeQueries({ queryKey: queryKeys.job(jobId) });
      
      // Invalidate jobs list
      queryClient.invalidateQueries({ queryKey: queryKeys.jobs() });
      
      addNotification({
        type: 'success',
        title: 'Job Deleted',
        message: 'Job has been deleted successfully.',
      });
    },
    onError: (error: any) => {
      addNotification({
        type: 'error',
        title: 'Failed to Delete Job',
        message: error.message || 'An error occurred while deleting the job.',
      });
    },
  });
}

// Hook for running a job
export function useRunJob() {
  const queryClient = useQueryClient();
  const addNotification = useAppStore((state) => state.addNotification);
  
  return useMutation({
    mutationFn: (jobId: string) => apiService.runJob(jobId),
    onSuccess: (_, jobId) => {
      // Invalidate job data to reflect new execution
      queryClient.invalidateQueries({ queryKey: queryKeys.job(jobId) });
      queryClient.invalidateQueries({ queryKey: queryKeys.jobExecutions(jobId) });
      
      addNotification({
        type: 'success',
        title: 'Job Started',
        message: 'Job execution has been started successfully.',
      });
    },
    onError: (error: unknown) => {
      addNotification({
        type: 'error',
        title: 'Failed to Start Job',
        message: error.message || 'An error occurred while starting the job.',
      });
    },
  });
}

// Hook for getting job statistics
export function useJobStats() {
  const { data: jobs } = useJobs();
  
  return {
    total: jobs?.length || 0,
    running: jobs?.filter(job => job.status === 'running').length || 0,
    completed: jobs?.filter(job => job.status === 'completed').length || 0,
    failed: jobs?.filter(job => job.status === 'failed').length || 0,
    pending: jobs?.filter(job => job.status === 'pending').length || 0,
  };
}

// Utility function to clear jobs cache and force refresh
export function useClearJobsCache() {
  const queryClient = useQueryClient();
  
  return () => {
    console.log('🔄 Clearing jobs cache and forcing refresh...');
    
    // Clear all job-related queries
    queryClient.removeQueries({ queryKey: queryKeys.jobs() });
    queryClient.removeQueries({ queryKey: ['jobs'] });
    
    // Clear browser cache for API calls
    if ('caches' in window) {
      caches.keys().then(cacheNames => {
        cacheNames.forEach(cacheName => {
          if (cacheName.includes('api') || cacheName.includes('job')) {
            caches.delete(cacheName);
            console.log('🔄 Cleared cache:', cacheName);
          }
        });
      });
    }
    
    // Force refetch
    queryClient.invalidateQueries({ queryKey: queryKeys.jobs() });
    
    console.log('✅ Jobs cache cleared and refresh triggered');
  };
}