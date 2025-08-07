import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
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
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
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
import { useJobs } from '@/hooks/useJobs'
import { useWebSocketConnection, useJobStatusWebSocket, useWebSocketSubscription } from '@/hooks/useWebSocket'
import { JobStatus } from '@/types/job'
import type { JobFilters } from '@/types/api'
import { 
  Clock, 
  Activity, 
  CheckCircle, 
  XCircle, 
  Plus,
  Search,
  Filter,
  RefreshCw
} from 'lucide-react'

export default function ListJobs() {
  const navigate = useNavigate()
  const [filters, setFilters] = useState<JobFilters>({})
  const [searchTerm, setSearchTerm] = useState('')

  // WebSocket connection for real-time job updates
  const { isConnected } = useWebSocketConnection()

  // Subscribe to real-time job status updates
  useJobStatusWebSocket(true)

  // Subscribe to job updates and refetch when jobs change
  useWebSocketSubscription<{ jobId: string; status: JobStatus; timestamp: number }>(
    'job_status_update', 
    (data) => {
      console.log('Jobs page received job status update:', data)
      refetch() // Refetch jobs when any job status changes
    }, 
    isConnected
  )

  const {
    data: jobs,
    isLoading,
    error,
    refetch
  } = useJobs(filters)

  // Filter jobs based on search term
  const filteredJobs = jobs?.filter(job => 
    job.job_name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    job.description?.toLowerCase().includes(searchTerm.toLowerCase())
  ) || []

  const handleFilterChange = (key: keyof JobFilters, value: string | undefined) => {
    setFilters(prev => ({
      ...prev,
      [key]: value ? [value] : undefined
    }))
  }

  const handleJobClick = (job: { job_id: string }) => {
    navigate(`/create-job/details/${job.job_id}`)
  }

  const handleCreateJob = () => {
    navigate('/create-job')
  }

  const getStatusBadge = (status: string) => {
    const statusConfig = {
      [JobStatus.PENDING]: { variant: 'secondary' as const, icon: Clock },
      [JobStatus.RUNNING]: { variant: 'default' as const, icon: Activity },
      [JobStatus.COMPLETED]: { variant: 'secondary' as const, icon: CheckCircle },
      [JobStatus.FAILED]: { variant: 'destructive' as const, icon: XCircle },
      [JobStatus.CANCELLED]: { variant: 'outline' as const, icon: XCircle },
      [JobStatus.SCHEDULED]: { variant: 'outline' as const, icon: Clock }
    }
    
    const config = statusConfig[status as JobStatus] || statusConfig[JobStatus.PENDING]
    const Icon = config.icon
    
    return (
      <Badge variant={config.variant} className="flex items-center gap-1">
        <Icon className="h-3 w-3" />
        {status}
      </Badge>
    )
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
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
                  <BreadcrumbLink href="#">
                    Document Sourcing
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbPage>All Jobs</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          </div>
        </header>
        
        <div className="flex flex-1 flex-col gap-4 p-2 sm:p-4 pt-0">
          <div className="@container/main min-h-[100vh] flex-1 rounded-xl bg-muted/50 md:min-h-min">
            <div className="w-full max-w-7xl mx-auto space-y-4 sm:space-y-6 p-2 sm:p-4 md:p-6 lg:p-8 pt-4 sm:pt-6">
              
              {/* Header */}
              <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                <div>
                  <h1 className="text-2xl sm:text-3xl font-bold">All Jobs</h1>
                  <p className="text-sm sm:text-base text-muted-foreground">
                    Manage and monitor your document sourcing jobs
                  </p>
                </div>
                <Button onClick={handleCreateJob} className="flex items-center gap-2">
                  <Plus className="h-4 w-4" />
                  Create New Job
                </Button>
              </div>

              {/* Filters and Search */}
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center gap-2">
                    <Filter className="h-4 w-4" />
                    Filters & Search
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex flex-col sm:flex-row gap-4">
                    <div className="flex-1">
                      <div className="relative">
                        <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                        <Input
                          placeholder="Search jobs by name or description..."
                          value={searchTerm}
                          onChange={(e) => setSearchTerm(e.target.value)}
                          className="pl-10"
                        />
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <Select
                        value={filters.status?.[0] || 'all'}
                        onValueChange={(value) => handleFilterChange('status', value === 'all' ? undefined : value)}
                      >
                        <SelectTrigger className="w-[140px]">
                          <SelectValue placeholder="Status" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="all">All Statuses</SelectItem>
                          <SelectItem value={JobStatus.PENDING}>Pending</SelectItem>
                          <SelectItem value={JobStatus.RUNNING}>Running</SelectItem>
                          <SelectItem value={JobStatus.COMPLETED}>Completed</SelectItem>
                          <SelectItem value={JobStatus.FAILED}>Failed</SelectItem>
                          <SelectItem value={JobStatus.CANCELLED}>Cancelled</SelectItem>
                          <SelectItem value={JobStatus.SCHEDULED}>Scheduled</SelectItem>
                        </SelectContent>
                      </Select>
                      <Button
                        variant="outline"
                        size="icon"
                        onClick={() => refetch()}
                        disabled={isLoading}
                      >
                        <RefreshCw className={`h-4 w-4 ${isLoading ? 'animate-spin' : ''}`} />
                      </Button>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Jobs Table */}
              <Card>
                <CardHeader>
                  <CardTitle>
                    Jobs ({filteredJobs.length})
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  {isLoading ? (
                    <div className="flex items-center justify-center py-8">
                      <LoadingSpinner />
                    </div>
                  ) : error ? (
                    <div className="text-center py-8">
                      <p className="text-red-500">Error loading jobs: {error.message}</p>
                      <Button variant="outline" onClick={() => refetch()} className="mt-2">
                        Try Again
                      </Button>
                    </div>
                  ) : filteredJobs.length === 0 ? (
                    <div className="text-center py-8">
                      <p className="text-muted-foreground">
                        {searchTerm || filters.status ? 'No jobs match your filters' : 'No jobs found'}
                      </p>
                      {!searchTerm && !filters.status && (
                        <Button onClick={handleCreateJob} className="mt-2">
                          Create Your First Job
                        </Button>
                      )}
                    </div>
                  ) : (
                    <div className="rounded-md border">
                      <Table>
                        <TableHeader>
                          <TableRow>
                            <TableHead>Job Name</TableHead>
                            <TableHead>Status</TableHead>
                            <TableHead>Type</TableHead>
                            <TableHead>Created</TableHead>
                            <TableHead>Last Updated</TableHead>
                            <TableHead className="text-right">Actions</TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          {filteredJobs.map((job) => (
                            <TableRow
                              key={job.job_id}
                              className="cursor-pointer hover:bg-muted/50"
                              onClick={() => handleJobClick(job)}
                            >
                              <TableCell>
                                <div>
                                  <div className="font-medium">{job.job_name}</div>
                                  {job.description && (
                                    <div className="text-sm text-muted-foreground truncate max-w-[200px]">
                                      {job.description}
                                    </div>
                                  )}
                                </div>
                              </TableCell>
                              <TableCell>
                                {getStatusBadge(job.status)}
                              </TableCell>
                              <TableCell>
                                <Badge variant="outline">{job.job_type}</Badge>
                              </TableCell>
                              <TableCell className="text-sm text-muted-foreground">
                                {formatDate(job.created_at)}
                              </TableCell>
                              <TableCell className="text-sm text-muted-foreground">
                                {formatDate(job.updated_at)}
                              </TableCell>
                              <TableCell className="text-right">
                                <Button
                                  variant="ghost"
                                  size="sm"
                                  onClick={(e) => {
                                    e.stopPropagation()
                                    handleJobClick(job)
                                  }}
                                >
                                  View Details
                                </Button>
                              </TableCell>
                            </TableRow>
                          ))}
                        </TableBody>
                      </Table>
                    </div>
                  )}
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}
