import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { apiService } from '@/services/api'
import { toast } from 'sonner'
import type { DocIQSettings, DocIQSettingsResponse, DocIQHealthStatus } from '@/types/api'

// Query keys for DocIQ™ settings
export const dociqSettingsKeys = {
  all: ['dociq-settings'] as const,
  settings: () => [...dociqSettingsKeys.all, 'settings'] as const,
  health: () => [...dociqSettingsKeys.all, 'health'] as const,
}

// Re-export types for convenience
export type { DocIQSettings, DocIQSettingsResponse, DocIQHealthStatus }

/**
 * Hook to fetch DocIQ™ settings
 */
export const useDocIQSettings = () => {
  return useQuery({
    queryKey: dociqSettingsKeys.settings(),
    queryFn: () => apiService.getDocIQSettings(),
    staleTime: 5 * 60 * 1000, // 5 minutes
    gcTime: 10 * 60 * 1000, // 10 minutes
    retry: 2,
    retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
  })
}

/**
 * Hook to update DocIQ™ settings
 */
export const useUpdateDocIQSettings = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (settings: DocIQSettings) => apiService.updateDocIQSettings(settings),
    onSuccess: (data) => {
      // Update the cache with new settings
      queryClient.setQueryData(dociqSettingsKeys.settings(), data)
      
      // Invalidate related queries
      queryClient.invalidateQueries({ queryKey: dociqSettingsKeys.all })
      
      // Show success toast
      toast.success('DocIQ™ settings saved successfully', {
        description: 'Your configuration has been updated and is now active.',
      })
    },
    onError: (error: any) => {
      console.error('Failed to update DocIQ™ settings:', error)
      
      // Show error toast with specific message
      toast.error('Failed to save DocIQ™ settings', {
        description: error.getUserMessage?.() || error.message || 'An unexpected error occurred',
      })
    },
  })
}

/**
 * Hook to reset DocIQ™ settings to defaults
 */
export const useResetDocIQSettings = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: () => apiService.resetDocIQSettings(),
    onSuccess: (data) => {
      // Update the cache with reset settings
      queryClient.setQueryData(dociqSettingsKeys.settings(), data)
      
      // Invalidate related queries
      queryClient.invalidateQueries({ queryKey: dociqSettingsKeys.all })
      
      // Show success toast
      toast.success('DocIQ™ settings reset successfully', {
        description: 'All settings have been restored to their default values.',
      })
    },
    onError: (error: any) => {
      console.error('Failed to reset DocIQ™ settings:', error)
      
      // Show error toast
      toast.error('Failed to reset DocIQ™ settings', {
        description: error.getUserMessage?.() || error.message || 'An unexpected error occurred',
      })
    },
  })
}

/**
 * Hook to check DocIQ™ system health
 */
export const useDocIQHealth = (options?: { enabled?: boolean; refetchInterval?: number }) => {
  return useQuery({
    queryKey: dociqSettingsKeys.health(),
    queryFn: () => apiService.testDocIQConnection(),
    enabled: options?.enabled ?? true,
    refetchInterval: options?.refetchInterval ?? 30000, // 30 seconds
    staleTime: 10 * 1000, // 10 seconds
    gcTime: 60 * 1000, // 1 minute
    retry: 1,
    retryDelay: 2000,
  })
}

/**
 * Hook to test DocIQ™ connection manually
 */
export const useTestDocIQConnection = () => {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: () => apiService.testDocIQConnection(),
    onSuccess: (data) => {
      // Update the health cache
      queryClient.setQueryData(dociqSettingsKeys.health(), data)
      
      // Show appropriate toast based on status
      if (data.overall_status === 'healthy') {
        toast.success('DocIQ™ connection successful', {
          description: 'All services are running and accessible.',
        })
      } else if (data.overall_status === 'degraded') {
        toast.warning('DocIQ™ connection partially successful', {
          description: 'Some services may be experiencing issues.',
        })
      } else {
        toast.error('DocIQ™ connection failed', {
          description: 'Unable to connect to DocIQ™ services.',
        })
      }
    },
    onError: (error: any) => {
      console.error('DocIQ™ connection test failed:', error)
      
      toast.error('DocIQ™ connection test failed', {
        description: error.getUserMessage?.() || error.message || 'Unable to test connection',
      })
    },
  })
}

/**
 * Hook to get DocIQ™ settings with optimistic updates
 */
export const useDocIQSettingsWithOptimistic = () => {
  const queryClient = useQueryClient()
  const { data: settings, ...query } = useDocIQSettings()

  const updateSettings = useMutation({
    mutationFn: (newSettings: DocIQSettings) => apiService.updateDocIQSettings(newSettings),
    onMutate: async (newSettings) => {
      // Cancel any outgoing refetches
      await queryClient.cancelQueries({ queryKey: dociqSettingsKeys.settings() })

      // Snapshot the previous value
      const previousSettings = queryClient.getQueryData(dociqSettingsKeys.settings())

      // Optimistically update to the new value
      queryClient.setQueryData(dociqSettingsKeys.settings(), (old: any) => ({
        ...old,
        settings: newSettings,
        last_updated: new Date().toISOString(),
      }))

      // Return a context object with the snapshotted value
      return { previousSettings }
    },
    onError: (error, _newSettings, context) => {
      // If the mutation fails, use the context returned from onMutate to roll back
      if (context?.previousSettings) {
        queryClient.setQueryData(dociqSettingsKeys.settings(), context.previousSettings)
      }
      
      toast.error('Failed to save DocIQ™ settings', {
        description: (error as any)?.getUserMessage?.() || (error as Error)?.message || 'Changes have been reverted',
      })
    },
    onSuccess: () => {
      toast.success('DocIQ™ settings saved successfully')
    },
    onSettled: () => {
      // Always refetch after error or success
      queryClient.invalidateQueries({ queryKey: dociqSettingsKeys.settings() })
    },
  })

  return {
    settings,
    updateSettings,
    ...query,
  }
}

/**
 * Hook to prefetch DocIQ™ settings
 */
export const usePrefetchDocIQSettings = () => {
  const queryClient = useQueryClient()

  return () => {
    queryClient.prefetchQuery({
      queryKey: dociqSettingsKeys.settings(),
      queryFn: () => apiService.getDocIQSettings(),
      staleTime: 5 * 60 * 1000,
    })
  }
}