import { useState, useCallback } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { AppSidebar } from '@/components/app-sidebar'
import { SidebarProvider, SidebarInset, SidebarTrigger } from '@/components/ui/sidebar'
import { Separator } from '@/components/ui/separator'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { DataTable } from '@/components/ui/DataTable'
import { Tabs, TabsList, TabsTrigger, TabsContent } from '@/components/ui/tabs'
import { LoadingSpinner } from '@/components/ui/LoadingSpinner'
import { useJob, useJobExecutions, useJobExecutionHistory, useStopExecution } from '@/hooks/useJob'
import { useQueryClient } from '@tanstack/react-query'
import { useAppStore } from '@/store/app-store'
import { apiService } from '@/services/api'
import { formatDistanceToNow, format } from 'date-fns'
import { safeFormatDistanceToNow } from '../../../utils/dateUtils'
import { 
  Play, 

  Pause, 
  Edit, 
  Trash2, 
  Download, 
  RefreshCw,
  Clock,
  FileText,
  BarChart3,
  Settings,
  AlertCircle,
  CheckCircle,
  XCircle
} from 'lucide-react'
import type { JobExecution } from '@/types/job'

export default function JobDetails() {
  const { jobId } = useParams<{ jobId: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [activeTab, setActiveTab] = useState('overview')
  const [executionPage, setExecutionPage] = useState(1)
  const [executionFilter, setExecutionFilter] = useState<string>('')
  
  const addNotification = useAppStore((state) => state.addNotification)
  const activeExecutions = useAppStore((state) => state.activeExecutions)
  
  const { data: job, isLoading: jobLoading, error: jobError } = useJob(jobId!)
  const shouldFetchExecutions = activeTab === 'history';
  const { data: executions, isLoading: executionsLoading } = useJobExecutions(jobId!, shouldFetchExecutions);
  const { data: executionHistory } = useJobExecutionHistory(jobId!, {
    page: executionPage,
    limit: 10,
    status: executionFilter || undefined
  }, shouldFetchExecutions);
  
  const stopExecutionMutation = useStopExecution()

  const [isStarting, setIsStarting] = useState(false)

  const handleRunJob = useCallback(async () => {
    if (!jobId) return
    
    setIsStarting(true)
    try {
      await apiService.runJob(jobId)
      
      // Invalidate queries to refresh job data and show updated status
      queryClient.invalidateQueries({ queryKey: ['job', jobId] })
      queryClient.invalidateQueries({ queryKey: ['jobs'] })
      queryClient.invalidateQueries({ queryKey: ['job-executions', jobId] })
      
      addNotification({
        type: 'success',
        title: 'Job Started',
        message: 'Job execution has been started successfully.',
      })
    } catch (error: any) {
      addNotification({
        type: 'error',
        title: 'Failed to Start Job',
        message: error.message || 'An error occurred while starting the job.',
      })
    } finally {
      setIsStarting(false)
    }
  }, [jobId, addNotification, queryClient])

  const handleStopJob = useCallback(async () => {
    if (!jobId) return;

    const latestExecution = executions?.[0];
    if (latestExecution) {
      stopExecutionMutation.mutate({
        jobId,
        executionId: latestExecution.execution_id
      });
    } else {
      // No execution, but backend allows stopping by jobId
      try {
        await apiService.stopJob(jobId);
        addNotification({
          type: 'success',
          title: 'Job Paused',
          message: 'Job has been paused successfully.',
        });
        queryClient.invalidateQueries({ queryKey: ['job', jobId] });
        queryClient.invalidateQueries({ queryKey: ['jobs'] });
        queryClient.invalidateQueries({ queryKey: ['job-executions', jobId] });
      } catch (error: any) {
        addNotification({
          type: 'error',
          title: 'Failed to Pause Job',
          message: error.message || 'An error occurred while pausing the job.',
        });
      }
    }
  }, [jobId, executions, stopExecutionMutation, addNotification])

  const handleDeleteJob = useCallback(async () => {
    if (!jobId || !job) return
    
    if (!confirm(`Are you sure you want to delete the job "${job.job_name}"? This action cannot be undone.`)) {
      return
    }
    
    try {
      await apiService.deleteJob(jobId)
      addNotification({
        type: 'success',
        title: 'Job Deleted',
        message: 'Job has been deleted successfully.',
      })
      navigate('/create-job/list')
    } catch (error: any) {
      addNotification({
        type: 'error',
        title: 'Failed to Delete Job',
        message: error.message || 'An error occurred while deleting the job.',
      })
    }
  }, [jobId, job, addNotification, navigate])

  const handleDownloadResults = useCallback(async (executionId: string) => {
    if (!jobId) return
    
    try {
      const blob = await apiService.downloadExecutionResults(jobId, executionId)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `job-${jobId}-execution-${executionId}-results.json`
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
      
      addNotification({
        type: 'success',
        title: 'Download Started',
        message: 'Results download has been started.',
      })
    } catch (error: any) {
      addNotification({
        type: 'error',
        title: 'Download Failed',
        message: error.message || 'Failed to download results.',
      })
    }
  }, [jobId, addNotification])

  if (jobLoading) {
    return (
      <SidebarProvider>
        <AppSidebar />
        <SidebarInset>
          <header className="flex h-16 shrink-0 items-center gap-2 transition-[width,height] ease-linear group-has-[[data-collapsible=icon]]/sidebar-wrapper:h-12">
            <div className="flex items-center gap-2 px-4">
              <SidebarTrigger className="-ml-1" />
              <Separator orientation="vertical" className="mr-2 h-4" />
              <Breadcrumb>
                <BreadcrumbList>
                  <BreadcrumbItem className="hidden md:block">
                    <BreadcrumbLink href="#">
                      Document Sourcing
                    </BreadcrumbLink>
                  </BreadcrumbItem>
                  <BreadcrumbSeparator className="hidden md:block" />
                  <BreadcrumbItem>
                    <BreadcrumbLink href="/create-job/list">Jobs</BreadcrumbLink>
                  </BreadcrumbItem>
                  <BreadcrumbSeparator className="hidden md:block" />
                  <BreadcrumbItem>
                    <BreadcrumbPage>Loading...</BreadcrumbPage>
                  </BreadcrumbItem>
                </BreadcrumbList>
              </Breadcrumb>
            </div>
          </header>
          <div className="flex flex-1 flex-col gap-4 p-4 pt-0">
            <div className="flex items-center justify-center h-64">
              <LoadingSpinner className="h-8 w-8" data-testid="loading-spinner" />
            </div>
          </div>
        </SidebarInset>
      </SidebarProvider>
    )
  }

  if (jobError || !job) {
    return (
      <SidebarProvider>
        <AppSidebar />
        <SidebarInset>
          <header className="flex h-16 shrink-0 items-center gap-2 transition-[width,height] ease-linear group-has-[[data-collapsible=icon]]/sidebar-wrapper:h-12">
            <div className="flex items-center gap-2 px-4">
              <SidebarTrigger className="-ml-1" />
              <Separator orientation="vertical" className="mr-2 h-4" />
              <Breadcrumb>
                <BreadcrumbList>
                  <BreadcrumbItem className="hidden md:block">
                    <BreadcrumbLink href="#">
                      Document Sourcing
                    </BreadcrumbLink>
                  </BreadcrumbItem>
                  <BreadcrumbSeparator className="hidden md:block" />
                  <BreadcrumbItem>
                    <BreadcrumbLink href="/create-job/list">Jobs</BreadcrumbLink>
                  </BreadcrumbItem>
                  <BreadcrumbSeparator className="hidden md:block" />
                  <BreadcrumbItem>
                    <BreadcrumbPage>Not Found</BreadcrumbPage>
                  </BreadcrumbItem>
                </BreadcrumbList>
              </Breadcrumb>
            </div>
          </header>
          <div className="flex flex-1 flex-col gap-4 p-4 pt-0">
            <div className="flex flex-col items-center justify-center h-64 space-y-4">
              <AlertCircle className="h-12 w-12 text-muted-foreground" />
              <div className="text-center">
                <h2 className="text-lg font-semibold">Job Not Found</h2>
                <p className="text-muted-foreground">
                  The job you're looking for doesn't exist or you don't have permission to view it.
                </p>
              </div>
              <Button onClick={() => navigate('/create-job/list')} variant="outline">
                Back to Jobs
              </Button>
            </div>
          </div>
        </SidebarInset>
      </SidebarProvider>
    )
  }

  const latestExecution = executions?.[0]
  const isRunning = job.status === 'running' || latestExecution?.status === 'running'
  const canRun = ['pending', 'completed', 'failed', 'cancelled'].includes(job.status)
  const canPause = isRunning

  // Get real-time progress if available
  const realtimeProgress = latestExecution?.execution_id 
    ? activeExecutions.get(latestExecution.execution_id)
    : undefined

  const currentProgress = realtimeProgress || latestExecution?.progress

  const executionColumns = [
    {
      key: 'execution_id',
      header: 'Execution ID',
      render: (value: string) => (
        <span className="font-mono text-sm">{value.slice(0, 8)}...</span>
      )
    },
    {
      key: 'started_at',
      header: 'Started',
      render: (value: string) => (
        <div className="space-y-1">
          <div className="text-sm">{format(new Date(value), 'MMM dd, yyyy')}</div>
          <div className="text-xs text-muted-foreground">{format(new Date(value), 'HH:mm:ss')}</div>
        </div>
      )
    },
    {
      key: 'status',
      header: 'Status',
      render: (value: string) => <StatusBadge status={value} />
    },
    {
      key: 'progress',
      header: 'Progress',
      render: (value: any, row: JobExecution) => {
        if (row.status === 'running' && value) {
          return (
            <div className="space-y-1">
              <Progress value={value.percentage} className="w-20" />
              <div className="text-xs text-muted-foreground">
                {value.urls_processed}/{value.urls_discovered} URLs
              </div>
            </div>
          )
        }
        if (row.status === 'completed') {
          return <Badge variant="secondary">100%</Badge>
        }
        return <span className="text-muted-foreground">-</span>
      }
    },
    {
      key: 'results',
      header: 'Results',
      render: (value: any, row: JobExecution) => {
        if (row.status === 'completed' && value) {
          return (
            <div className="text-sm">
              <div>{value.documents_extracted} docs</div>
              <div className="text-xs text-muted-foreground">
                {value.files_downloaded} files
              </div>
            </div>
          )
        }
        return <span className="text-muted-foreground">-</span>
      }
    },
    {
      key: 'actions',
      header: 'Actions',
      render: (_: unknown, row: JobExecution) => (
        <div className="flex items-center space-x-2">
          {row.status === 'completed' && (
            <Button
              size="sm"
              variant="outline"
              onClick={() => handleDownloadResults(row.execution_id)}
            >
              <Download className="h-4 w-4" />
            </Button>
          )}
          {row.status === 'running' && (
            <Button
              size="sm"
              variant="outline"
              onClick={() => stopExecutionMutation.mutate({
                jobId: jobId!,
                executionId: row.execution_id
              })}
              disabled={stopExecutionMutation.isPending}
            >
              <Pause className="h-4 w-4" />
            </Button>
          )}
        </div>
      )
    }
  ]

  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset>
        <header className="flex h-16 shrink-0 items-center gap-2 transition-[width,height] ease-linear group-has-[[data-collapsible=icon]]/sidebar-wrapper:h-12">
          <div className="flex items-center gap-2 px-4">
            <SidebarTrigger className="-ml-1" />
            <Separator orientation="vertical" className="mr-2 h-4" />
            <Breadcrumb>
              <BreadcrumbList>
                <BreadcrumbItem className="hidden md:block">
                  <BreadcrumbLink href="#">
                    Document Sourcing
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbLink href="/create-job/list">Jobs</BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbPage>{job.job_name}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          </div>
        </header>
        <div className="flex flex-1 flex-col gap-4 p-4 pt-0">
          <div className="@container/main min-h-[100vh] flex-1 rounded-xl bg-muted/50 md:min-h-min">
            <div className="w-full max-w-7xl mx-auto space-y-4 sm:space-y-6 p-2 sm:p-4 md:p-6 lg:p-8 pt-4 sm:pt-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="space-y-1">
            <div className="flex items-center space-x-3">
              <h1 className="text-3xl font-bold">{job.job_name}</h1>
              <StatusBadge status={job.status} />
            </div>
            <p className="text-muted-foreground">{job.description}</p>
            <div className="flex items-center space-x-4 text-sm text-muted-foreground">
              <span>ID: {job.job_id}</span>
              <span>Created: {safeFormatDistanceToNow(job.created_at, 'Unknown')}</span>
              <span>Type: {job.job_type?.replace('_', ' ') || 'Unknown'}</span>
              <Badge variant="outline">{job.priority}</Badge>
            </div>
          </div>
          
          {/* Action Buttons */}
          <div className="flex items-center gap-1">
            <Button
              onClick={handleRunJob}
              disabled={!canRun || isStarting}
              className="bg-green-600 hover:bg-green-700"
            >
              {isStarting ? (
                <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <Play className="h-4 w-4 mr-2" />
              )}
              {isStarting ? 'Starting...' : 'Run'}
            </Button>
            
            <Button
              onClick={handleStopJob}
              disabled={!canPause}
              variant="outline"
            >
              <Pause className="h-4 w-4 mr-2" />
              Pause
            </Button>
            
            <Button
              onClick={() => navigate(`/create-job/edit/${jobId}`)}
              variant="outline"
            >
              <Edit className="h-4 w-4 mr-2" />
              Edit
            </Button>
            
            <Button onClick={handleDeleteJob} variant="outline">
              <Trash2 className="h-4 w-4 mr-2" />
              Delete
            </Button>
          </div>
        </div>

        {/* Real-time Progress */}
        {isRunning && currentProgress && (
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center space-x-2">
                <RefreshCw className="h-5 w-5 animate-spin" />
                <span>Execution in Progress</span>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Overall Progress</span>
                  <span>{currentProgress.percentage.toFixed(1)}%</span>
                </div>
                <Progress value={currentProgress.percentage} className="w-full" />
              </div>
              
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                <div>
                  <div className="text-muted-foreground">URLs Discovered</div>
                  <div className="font-semibold">{currentProgress.urls_discovered}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">URLs Processed</div>
                  <div className="font-semibold">{currentProgress.urls_processed}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">Files Downloaded</div>
                  <div className="font-semibold">{currentProgress.files_downloaded}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">Errors</div>
                  <div className="font-semibold text-red-600">{currentProgress.errors}</div>
                </div>
              </div>
              
              {currentProgress.current_url && (
                <div className="text-sm">
                  <div className="text-muted-foreground">Currently Processing:</div>
                  <div className="font-mono text-xs bg-muted p-2 rounded truncate">
                    {currentProgress.current_url}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Tabbed Interface */}
        <Tabs value={activeTab} onValueChange={setActiveTab}>
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="overview" className="flex items-center space-x-2">
              <FileText className="h-4 w-4" />
              <span>Overview</span>
            </TabsTrigger>
            <TabsTrigger value="history" className="flex items-center space-x-2">
              <Clock className="h-4 w-4" />
              <span>History</span>
            </TabsTrigger>
            <TabsTrigger value="configuration" className="flex items-center space-x-2">
              <Settings className="h-4 w-4" />
              <span>Configuration</span>
            </TabsTrigger>
            <TabsTrigger value="analytics" className="flex items-center space-x-2">
              <BarChart3 className="h-4 w-4" />
              <span>Analytics</span>
            </TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Job Summary */}
              <Card>
                <CardHeader>
                  <CardTitle>Job Summary</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <div className="text-muted-foreground">Total Runs</div>
                      <div className="font-semibold">{job.metadata?.total_runs || 0}</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">Success Rate</div>
                      <div className="font-semibold">
                        {(job.metadata?.total_runs || 0) > 0 
                          ? `${(((job.metadata?.successful_runs || 0) / (job.metadata?.total_runs || 1)) * 100).toFixed(1)}%`
                          : 'N/A'
                        }
                      </div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">Documents Extracted</div>
                      <div className="font-semibold">{job.metadata?.total_documents_extracted || 0}</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">URLs Crawled</div>
                      <div className="font-semibold">{job.metadata?.total_urls_crawled || 0}</div>
                    </div>
                  </div>
                  
                  {job.metadata?.last_run && (
                    <div className="pt-4 border-t">
                      <div className="text-sm text-muted-foreground">Last Run</div>
                      <div className="font-semibold">
                        {safeFormatDistanceToNow(job.metadata?.last_run, 'Never')}
                      </div>
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* Latest Execution */}
              {latestExecution && (
                <Card>
                  <CardHeader>
                    <CardTitle>Latest Execution</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="flex items-center justify-between">
                      <StatusBadge status={latestExecution.status} />
                      <span className="text-sm text-muted-foreground">
                        {safeFormatDistanceToNow(latestExecution?.started_at, 'Not started')}
                      </span>
                    </div>
                    
                    {latestExecution.results && (
                      <div className="grid grid-cols-2 gap-4 text-sm">
                        <div>
                          <div className="text-muted-foreground">Documents</div>
                          <div className="font-semibold">{latestExecution.results.documents_extracted}</div>
                        </div>
                        <div>
                          <div className="text-muted-foreground">Files</div>
                          <div className="font-semibold">{latestExecution.results.files_downloaded}</div>
                        </div>
                        <div>
                          <div className="text-muted-foreground">Size</div>
                          <div className="font-semibold">{latestExecution.results.total_size_mb.toFixed(1)} MB</div>
                        </div>
                        <div>
                          <div className="text-muted-foreground">Duration</div>
                          <div className="font-semibold">
                            {Math.round(latestExecution.results.processing_time_seconds / 60)}m
                          </div>
                        </div>
                      </div>
                    )}
                    
                    {latestExecution.error_message && (
                      <div className="p-3 bg-red-50 border border-red-200 rounded-md">
                        <div className="flex items-center space-x-2 text-red-800">
                          <XCircle className="h-4 w-4" />
                          <span className="font-medium">Error</span>
                        </div>
                        <p className="text-sm text-red-700 mt-1">
                          {latestExecution.error_message}
                        </p>
                      </div>
                    )}
                  </CardContent>
                </Card>
              )}
            </div>

            {/* URLs */}
            <Card>
              <CardHeader>
                <CardTitle>Target URLs ({job.urls?.length || 0})</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {job.urls?.map((url, index) => (
                    <div key={index} className="flex items-center space-x-2 p-2 bg-muted rounded">
                      <span className="font-mono text-sm flex-1 truncate">{url}</span>
                      <Button size="sm" variant="ghost" onClick={() => window.open(url, '_blank')}>
                        <FileText className="h-4 w-4" />
                      </Button>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="history" className="space-y-6">
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <CardTitle>Execution History</CardTitle>
                  <div className="flex items-center space-x-2">
                    <select
                      value={executionFilter}
                      onChange={(e) => setExecutionFilter(e.target.value)}
                      className="px-3 py-1 border border-input rounded-md text-sm"
                    >
                      <option value="">All Status</option>
                      <option value="running">Running</option>
                      <option value="completed">Completed</option>
                      <option value="failed">Failed</option>
                      <option value="cancelled">Cancelled</option>
                    </select>
                  </div>
                </div>
              </CardHeader>
              <CardContent>
                {(() => { console.log('Execution history data:', executionHistory); return null })()}
                {executionsLoading ? (
                  <div className="flex justify-center py-8">
                    <LoadingSpinner />
                  </div>
                ) : executionHistory && Array.isArray(executionHistory.items) && executionHistory.items.length > 0 ? (
                  <div className="space-y-4">
                    <DataTable
                      data={executionHistory.items ?? []}
                      columns={executionColumns}
                      loading={executionsLoading}
                    />
                    
                    {/* Pagination */}
                    {Math.ceil((executionHistory.total_count ?? 0) / (executionHistory.limit ?? 1)) > 1 && (
                      <div className="flex items-center justify-between">
                        <div className="text-sm text-muted-foreground">
                          Showing {((executionHistory.page - 1) * executionHistory.limit) + 1} to{' '}
                          {Math.min((executionHistory.page ?? 1) * (executionHistory.limit ?? 1), executionHistory.total_count ?? 0)} of{' '}
                          {executionHistory.total_count ?? 0} executions
                        </div>
                        <div className="flex items-center space-x-2">
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => setExecutionPage(p => Math.max(1, p - 1))}
                            disabled={!executionHistory.has_previous}
                          >
                            Previous
                          </Button>
                          <span className="text-sm">
                            Page {executionHistory.page} of {Math.ceil((executionHistory.total_count ?? 0) / (executionHistory.limit ?? 1))}
                          </span>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => setExecutionPage(p => p + 1)}
                            disabled={!executionHistory.has_next}
                          >
                            Next
                          </Button>
                        </div>
                      </div>
                    )}
                  </div>
                ) : (
                  <div className="text-center py-8 text-muted-foreground">
                    <div className="space-y-2">
                      <p>No execution history found</p>
                      {canRun && (
                        <p className="text-sm">
                          Click the <span className="inline-flex items-center gap-1 px-2 py-1 bg-green-100 text-green-800 rounded text-xs">
                            <Play className="h-3 w-3" />
                            Run Job
                          </span> button above to start this job and create executions.
                        </p>
                      )}
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="configuration" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Crawl Configuration */}
              <Card>
                <CardHeader>
                  <CardTitle>Crawl Configuration</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <div className="text-muted-foreground">Max Depth</div>
                      <div className="font-semibold">{job.crawl_config?.max_depth || 'N/A'}</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">Max URLs</div>
                      <div className="font-semibold">{job.crawl_config?.max_urls || 'N/A'}</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">Strategy</div>
                      <div className="font-semibold">{job.crawl_config?.strategy?.replace('_', ' ') || 'Unknown'}</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">Timeout</div>
                      <div className="font-semibold">{job.crawl_config?.request_timeout || 'N/A'}s</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">Delay</div>
                      <div className="font-semibold">{job.crawl_config?.delay_between_requests || 'N/A'}ms</div>
                    </div>
                    <div>
                      <div className="text-muted-foreground">Concurrent</div>
                      <div className="font-semibold">{job.crawl_config?.max_concurrent_requests || 'N/A'}</div>
                    </div>
                  </div>
                  
                  <div className="pt-3 border-t space-y-2">
                    <div className="flex items-center space-x-2">
                      {job.crawl_config?.follow_redirects ? (
                        <CheckCircle className="h-4 w-4 text-green-600" />
                      ) : (
                        <XCircle className="h-4 w-4 text-red-600" />
                      )}
                      <span className="text-sm">Follow Redirects</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      {job.crawl_config?.respect_robots_txt ? (
                        <CheckCircle className="h-4 w-4 text-green-600" />
                      ) : (
                        <XCircle className="h-4 w-4 text-red-600" />
                      )}
                      <span className="text-sm">Respect robots.txt</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      {job.crawl_config?.extract_media ? (
                        <CheckCircle className="h-4 w-4 text-green-600" />
                      ) : (
                        <XCircle className="h-4 w-4 text-red-600" />
                      )}
                      <span className="text-sm">Extract Media</span>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Schedule Configuration */}
              {job.schedule && (
                <Card>
                  <CardHeader>
                    <CardTitle>Schedule Configuration</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <div className="flex items-center space-x-2">
                      {job.schedule?.enabled ? (
                        <CheckCircle className="h-4 w-4 text-green-600" />
                      ) : (
                        <XCircle className="h-4 w-4 text-red-600" />
                      )}
                      <span className="text-sm font-medium">
                        {job.schedule?.enabled ? 'Enabled' : 'Disabled'}
                      </span>
                    </div>
                    
                    {job.schedule?.enabled && (
                      <div className="space-y-2 text-sm">
                        <div>
                          <div className="text-muted-foreground">Frequency</div>
                          <div className="font-semibold">{job.schedule?.frequency || 'N/A'}</div>
                        </div>
                        {job.schedule?.start_time && (
                          <div>
                            <div className="text-muted-foreground">Start Time</div>
                            <div className="font-semibold">{job.schedule?.start_time}</div>
                          </div>
                        )}
                        <div>
                          <div className="text-muted-foreground">Timezone</div>
                          <div className="font-semibold">{job.schedule?.timezone || 'N/A'}</div>
                        </div>
                        <div>
                          <div className="text-muted-foreground">Max Retries</div>
                          <div className="font-semibold">{job.schedule?.max_retries || 0}</div>
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>
              )}

              {/* Notifications */}
              {job.notifications && (
                <Card>
                  <CardHeader>
                    <CardTitle>Notifications</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    <div className="flex items-center space-x-2">
                      {job.notifications?.enabled ? (
                        <CheckCircle className="h-4 w-4 text-green-600" />
                      ) : (
                        <XCircle className="h-4 w-4 text-red-600" />
                      )}
                      <span className="text-sm font-medium">
                        {job.notifications?.enabled ? 'Enabled' : 'Disabled'}
                      </span>
                    </div>
                    
                    {job.notifications?.enabled && (
                      <div className="space-y-2">
                        <div className="flex items-center space-x-2">
                          {job.notifications?.email_enabled ? (
                            <CheckCircle className="h-4 w-4 text-green-600" />
                          ) : (
                            <XCircle className="h-4 w-4 text-red-600" />
                          )}
                          <span className="text-sm">Email Notifications</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          {job.notifications?.webhook_enabled ? (
                            <CheckCircle className="h-4 w-4 text-green-600" />
                          ) : (
                            <XCircle className="h-4 w-4 text-red-600" />
                          )}
                          <span className="text-sm">Webhook Notifications</span>
                        </div>
                        <div className="flex items-center space-x-2">
                          {job.notifications?.slack_enabled ? (
                            <CheckCircle className="h-4 w-4 text-green-600" />
                          ) : (
                            <XCircle className="h-4 w-4 text-red-600" />
                          )}
                          <span className="text-sm">Slack Notifications</span>
                        </div>
                      </div>
                    )}
                  </CardContent>
                </Card>
              )}
            </div>
          </TabsContent>

          <TabsContent value="analytics" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Analytics</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-center py-8 text-muted-foreground">
                  <BarChart3 className="h-12 w-12 mx-auto mb-4 opacity-50" />
                  <p>Analytics charts and metrics will be implemented in a future task.</p>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
            </div>
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}