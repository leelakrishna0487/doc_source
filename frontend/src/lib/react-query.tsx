import React from 'react';
import { QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { queryClient } from '@/store/query-client';

// Query keys factory for consistent key management
export const queryKeys = {
  all: ['jobs'] as const,
  jobs: () => [...queryKeys.all, 'list'] as const,
  job: (id: string) => [...queryKeys.all, 'detail', id] as const,
  jobExecutions: (jobId: string) => [...queryKeys.all, 'executions', jobId] as const,
  execution: (id: string) => [...queryKeys.all, 'execution', id] as const,
  analytics: (jobId?: string, dateRange?: string) => 
    [...queryKeys.all, 'analytics', jobId, dateRange] as const,
  systemAnalytics: (dateRange?: string) => 
    [...queryKeys.all, 'system-analytics', dateRange] as const,
} as const;

// Provider component with devtools
export function ReactQueryProvider({ children }: { children: React.ReactNode }) {
  return (
    <QueryClientProvider client={queryClient}>
      {children}
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  );
}

// Re-export the query client for direct access
export { queryClient };