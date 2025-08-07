import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { AppSidebar } from '@/components/app-sidebar'
import { SectionCards } from '@/components/section-cards'
import {
  SidebarProvider,
  SidebarInset,
  SidebarTrigger,
} from '@/components/ui/sidebar'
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
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
// Separator removed as it's not used
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { LoadingSpinner } from '@/components/ui/LoadingSpinner'
import { useJobs, useJobStats, useClearJobsCache } from '@/hooks/useJobs'
import {
  useWebSocketConnection,
  useJobStatusWebSocket,
  useWebSocketSubscription,
} from '@/hooks/useWebSocket'
import { JobStatus, type Job } from '@/types/job'
import type { JobFilters } from '@/types/api'
import {
  Activity,
  Clock,
  CheckCircle,
  XCircle,
  MoreHorizontal,
  Plus,
  Search,
  TrendingUp,
  Users,
  Server,
  Database,
} from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

export default function Dashboard() {
  const navigate = useNavigate()
  const [filters, setFilters] = useState<JobFilters>({})
  const [searchTerm, setSearchTerm] = useState('')

  // Data fetching
  const { data: jobs, isLoading, error, refetch } = useJobs(filters)
  const jobStats = useJobStats()
  const clearJobsCache = useClearJobsCache()
  
  // Debug: Add direct API test
  const testDirectAPI = async () => {
    console.log('🔍 Testing direct API call...')
    try {
      const response = await fetch('http://localhost:8000/api/crawlmaster/jobs', {
        method: 'GET',
        headers: {
          'Cache-Control': 'no-cache',
          'Pragma': 'no-cache',
          'Content-Type': 'application/json'
        },
        cache: 'no-store'
      })
      
      console.log('✅ Direct API response status:', response.status)
      const data = await response.json()
      console.log('✅ Direct API response data:', data)
      
      if (response.ok && data.items) {
        console.log('✅ Direct API call successful, found', data.items.length, 'jobs')
      }
    } catch (error) {
      console.error('❌ Direct API call failed:', error)
    }
  }

  // WebSocket for real-time updates
  const { isConnected } = useWebSocketConnection()

  // Subscribe to real-time job status updates
  useJobStatusWebSocket(true)

  // Subscribe to individual job updates and refetch when jobs change
  useWebSocketSubscription<{
    jobId: string
    status: JobStatus
    timestamp: number
  }>(
    'job_status_update',
    data => {
      console.log('Received job status update:', data)
      refetch() // Refetch jobs when any job status changes
    },
    isConnected
  )

  // Subscribe to system events that might affect job list
  useWebSocketSubscription<{ type: string; jobId?: string; timestamp: number }>(
    'system_update',
    data => {
      console.log('Received system update:', data)
      if (data.type === 'job_created' || data.type === 'job_deleted') {
        refetch()
      }
    },
    isConnected
  )

  // Update search filter with debounce
  useEffect(() => {
    const timeoutId = setTimeout(() => {
      setFilters(prev => ({
        ...prev,
        search: searchTerm || undefined,
      }))
    }, 300)

    return () => clearTimeout(timeoutId)
  }, [searchTerm])

  const handleFilterChange = (key: keyof JobFilters, value: string) => {
    setFilters(prev => ({
      ...prev,
      [key]: value ? [value] : undefined,
    }))
  }

  // clearFilters function removed as it's not used in the new design

  const handleJobClick = (job: Job) => {
    navigate(`/create-job/details/${job.job_id}`)
  }

  const handleCreateJob = () => {
    navigate('/create-job')
  }

  const getStatusBadge = (status: string) => {
    const statusConfig = {
      [JobStatus.PENDING]: { variant: 'secondary' as const, icon: Clock },
      [JobStatus.RUNNING]: { variant: 'default' as const, icon: Activity },
      [JobStatus.COMPLETED]: {
        variant: 'secondary' as const,
        icon: CheckCircle,
      },
      [JobStatus.FAILED]: { variant: 'destructive' as const, icon: XCircle },
      [JobStatus.CANCELLED]: { variant: 'outline' as const, icon: XCircle },
      [JobStatus.SCHEDULED]: { variant: 'outline' as const, icon: Clock },
    }

    const config =
      statusConfig[status as JobStatus] || statusConfig[JobStatus.PENDING]
    const Icon = config.icon

    return (
      <Badge variant={config.variant} className="flex items-center gap-1">
        <Icon className="h-3 w-3" />
        {status}
      </Badge>
    )
  }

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
                  <BreadcrumbLink href="#">Document Sourcing</BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbPage>Dashboard</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          </div>
        </header>
        <div className="flex flex-1 flex-col gap-4 p-4 pt-0">
          <div className="@container/main min-h-[100vh] flex-1 rounded-xl bg-muted/50 md:min-h-min">
            <div className="flex-1 space-y-4 p-4 md:p-8 pt-6">
              {/* Header */}
              <div className="flex items-center justify-between space-y-2">
                <div>
                  <h2 className="text-3xl font-bold tracking-tight">
                    Dashboard
                  </h2>
                  <p className="text-muted-foreground">
                    Monitor and manage your crawling jobs
                  </p>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="flex items-center space-x-2 text-sm">
                    <div
                      className={`h-2 w-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}
                    />
                    <span
                      className={
                        isConnected ? 'text-green-600' : 'text-red-600'
                      }
                    >
                      {isConnected ? 'Connected' : 'Disconnected'}
                    </span>
                  </div>
                  <Button onClick={handleCreateJob}>
                    <Plus className="mr-2 h-4 w-4" />
                    Create Job
                  </Button>
                </div>
              </div>

              {/* Metrics Cards */}
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">
                      Total Jobs
                    </CardTitle>
                    <Database className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">{jobStats.total}</div>
                    <p className="text-xs text-muted-foreground">
                      All jobs in the system
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">
                      Running Jobs
                    </CardTitle>
                    <Activity className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">{jobStats.running}</div>
                    <p className="text-xs text-muted-foreground">
                      Currently executing
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">
                      Completed
                    </CardTitle>
                    <CheckCircle className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {jobStats.completed}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      Successfully finished
                    </p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">
                      Success Rate
                    </CardTitle>
                    <TrendingUp className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {jobStats.total > 0
                        ? `${Math.round((jobStats.completed / jobStats.total) * 100)}%`
                        : 'N/A'}
                    </div>
                    <p className="text-xs text-muted-foreground">
                      Overall success rate
                    </p>
                  </CardContent>
                </Card>
              </div>

              {/* Jobs Table */}
              <Card>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle>Recent Jobs</CardTitle>
                    <div className="flex items-center space-x-2">
                      <div className="relative">
                        <Search className="absolute left-2 top-2.5 h-4 w-4 text-muted-foreground" />
                        <Input
                          placeholder="Search jobs..."
                          value={searchTerm}
                          onChange={e => setSearchTerm(e.target.value)}
                          className="pl-8 w-[300px]"
                        />
                      </div>
                      <Select
                        value={filters.status?.[0] || 'all'}
                        onValueChange={value =>
                          handleFilterChange(
                            'status',
                            value === 'all' ? '' : value
                          )
                        }
                      >
                        <SelectTrigger className="w-[180px]">
                          <SelectValue placeholder="Filter by status" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="all">All Statuses</SelectItem>
                          <SelectItem value={JobStatus.PENDING}>
                            Pending
                          </SelectItem>
                          <SelectItem value={JobStatus.RUNNING}>
                            Running
                          </SelectItem>
                          <SelectItem value={JobStatus.COMPLETED}>
                            Completed
                          </SelectItem>
                          <SelectItem value={JobStatus.FAILED}>
                            Failed
                          </SelectItem>
                          <SelectItem value={JobStatus.CANCELLED}>
                            Cancelled
                          </SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  {isLoading ? (
                    <div className="flex items-center justify-center py-8">
                      <LoadingSpinner />
                    </div>
                  ) : error ? (
                    <div className="flex flex-col items-center justify-center py-8">
                      <XCircle className="h-8 w-8 text-red-500 mb-2" />
                      <p className="text-red-500 mb-4">Failed to load jobs</p>
                      <div className="flex gap-2">
                        <Button onClick={() => refetch()}>Retry</Button>
                        <Button
                          variant="outline"
                          onClick={() => {
                            clearJobsCache()
                            setTimeout(() => refetch(), 100)
                          }}
                        >
                          Clear Cache & Retry
                        </Button>
                        {import.meta.env.DEV && (
                          <Button
                            variant="outline"
                            onClick={testDirectAPI}
                          >
                            Test Direct API
                          </Button>
                        )}
                      </div>
                      {import.meta.env.DEV && (
                        <details className="mt-4 text-sm">
                          <summary className="cursor-pointer text-gray-600">
                            Debug Info
                          </summary>
                          <pre className="mt-2 p-2 bg-gray-100 rounded text-xs overflow-auto max-w-md">
                            {JSON.stringify(error, null, 2)}
                          </pre>
                        </details>
                      )}
                    </div>
                  ) : jobs && jobs.length > 0 ? (
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Name</TableHead>
                          <TableHead>Type</TableHead>
                          <TableHead>Status</TableHead>
                          <TableHead>Priority</TableHead>
                          <TableHead>Created</TableHead>
                          <TableHead>Progress</TableHead>
                          <TableHead className="text-right">Actions</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {jobs.map((job: Job) => (
                          <TableRow
                            key={job.job_id}
                            className="cursor-pointer hover:bg-muted/50"
                            onClick={() => handleJobClick(job)}
                          >
                            <TableCell className="font-medium">
                              <div>
                                <div className="font-semibold">
                                  {job.job_name}
                                </div>
                                <div className="text-sm text-muted-foreground truncate max-w-[200px]">
                                  {job.description}
                                </div>
                              </div>
                            </TableCell>
                            <TableCell>
                              <Badge variant="outline">
                                {job.job_type.replace('_', ' ')}
                              </Badge>
                            </TableCell>
                            <TableCell>{getStatusBadge(job.status)}</TableCell>
                            <TableCell>
                              <Badge
                                variant={
                                  job.priority === 'urgent'
                                    ? 'destructive'
                                    : job.priority === 'high'
                                      ? 'default'
                                      : 'secondary'
                                }
                              >
                                {job.priority}
                              </Badge>
                            </TableCell>
                            <TableCell className="text-sm text-muted-foreground">
                              {formatDistanceToNow(new Date(job.created_at), {
                                addSuffix: true,
                              })}
                            </TableCell>
                            <TableCell>
                              {job.status === 'running' ? (
                                <div className="space-y-1">
                                  <Progress value={75} className="w-[60px]" />
                                  <div className="text-xs text-muted-foreground">
                                    75%
                                  </div>
                                </div>
                              ) : job.status === 'completed' ? (
                                <div className="flex items-center space-x-1">
                                  <CheckCircle className="h-4 w-4 text-green-500" />
                                  <span className="text-sm">Done</span>
                                </div>
                              ) : (
                                <span className="text-sm text-muted-foreground">
                                  -
                                </span>
                              )}
                            </TableCell>
                            <TableCell className="text-right">
                              <Button variant="ghost" size="sm">
                                <MoreHorizontal className="h-4 w-4" />
                              </Button>
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  ) : (
                    <div className="flex flex-col items-center justify-center py-8">
                      <Database className="h-8 w-8 text-muted-foreground mb-2" />
                      <p className="text-muted-foreground mb-4">
                        {filters.search || filters.status
                          ? 'No jobs match your filters'
                          : 'No jobs found'}
                      </p>
                      {!filters.search && !filters.status && (
                        <Button onClick={handleCreateJob}>
                          <Plus className="mr-2 h-4 w-4" />
                          Create Your First Job
                        </Button>
                      )}
                    </div>
                  )}
                </CardContent>
              </Card>

              {/* System Status Cards */}
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">
                      System Health
                    </CardTitle>
                    <Server className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-sm">API Server</span>
                        <Badge
                          variant="secondary"
                          className="bg-green-100 text-green-800"
                        >
                          <div className="w-2 h-2 bg-green-500 rounded-full mr-1" />
                          Online
                        </Badge>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm">WebSocket</span>
                        <Badge
                          variant={isConnected ? 'secondary' : 'destructive'}
                          className={
                            isConnected ? 'bg-green-100 text-green-800' : ''
                          }
                        >
                          <div
                            className={`w-2 h-2 rounded-full mr-1 ${isConnected ? 'bg-green-500' : 'bg-red-500'}`}
                          />
                          {isConnected ? 'Connected' : 'Disconnected'}
                        </Badge>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">
                      Queue Status
                    </CardTitle>
                    <Users className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-sm">Pending</span>
                        <span className="font-medium">{jobStats.pending}</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm">Processing</span>
                        <span className="font-medium">{jobStats.running}</span>
                      </div>
                    </div>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">
                      Performance
                    </CardTitle>
                    <Activity className="h-4 w-4 text-muted-foreground" />
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-sm">Avg. Runtime</span>
                        <span className="font-medium">2.4m</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="text-sm">Error Rate</span>
                        <span className="font-medium">
                          {jobStats.total > 0
                            ? `${Math.round((jobStats.failed / jobStats.total) * 100)}%`
                            : '0%'}
                        </span>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            </div>

            {/* Add SectionCards component for additional dashboard metrics */}
            <div className="px-4 pb-4">
              <SectionCards />
            </div>
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}
