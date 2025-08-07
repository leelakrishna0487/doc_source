import { useState, useMemo } from 'react'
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
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from 'recharts'
import { Download, TrendingUp, TrendingDown, Activity, Clock, CheckCircle, XCircle, AlertCircle } from 'lucide-react'
import { format as formatDate, subDays } from 'date-fns'

// Mock data for analytics
const generateMockData = () => {
  const now = new Date()
  const days = Array.from({ length: 30 }, (_, i) => {
    const date = subDays(now, 29 - i)
    return {
      date: formatDate(date, 'MMM dd'),
      fullDate: date,
      jobs: Math.floor(Math.random() * 20) + 5,
      successful: Math.floor(Math.random() * 15) + 3,
      failed: Math.floor(Math.random() * 3) + 1,
      documents: Math.floor(Math.random() * 1000) + 100,
      avgDuration: Math.floor(Math.random() * 300) + 60,
      cpuUsage: Math.floor(Math.random() * 40) + 30,
      memoryUsage: Math.floor(Math.random() * 30) + 40,
    }
  })
  return days
}

const jobStatusData = [
  { name: 'Completed', value: 245, color: '#10b981' },
  { name: 'Running', value: 12, color: '#3b82f6' },
  { name: 'Failed', value: 23, color: '#ef4444' },
  { name: 'Queued', value: 8, color: '#f59e0b' },
]

const performanceMetrics = [
  {
    title: 'Total Jobs',
    value: '288',
    change: '+12.5%',
    trend: 'up',
    icon: Activity,
    description: 'Jobs executed this month'
  },
  {
    title: 'Success Rate',
    value: '85.1%',
    change: '+2.3%',
    trend: 'up',
    icon: CheckCircle,
    description: 'Jobs completed successfully'
  },
  {
    title: 'Avg Duration',
    value: '4.2m',
    change: '-8.7%',
    trend: 'down',
    icon: Clock,
    description: 'Average job execution time'
  },
  {
    title: 'Documents',
    value: '15.2K',
    change: '+18.9%',
    trend: 'up',
    icon: TrendingUp,
    description: 'Documents extracted this month'
  },
]

export default function Analytics() {
  const [dateRange, setDateRange] = useState('30d')
  const [jobType, setJobType] = useState('all')
  const [searchTerm, setSearchTerm] = useState('')
  
  const mockData = useMemo(() => generateMockData(), [])
  
  const filteredData = useMemo(() => {
    let filtered = mockData
    
    // Apply date range filter
    if (dateRange !== 'all') {
      const days = parseInt(dateRange.replace('d', ''))
      const cutoffDate = subDays(new Date(), days)
      filtered = filtered.filter(item => item.fullDate >= cutoffDate)
    }
    
    return filtered
  }, [mockData, dateRange])
  
  const exportData = (format: 'csv' | 'json') => {
    const dataToExport = filteredData.map(item => ({
      date: item.date,
      jobs: item.jobs,
      successful: item.successful,
      failed: item.failed,
      documents: item.documents,
      avgDuration: item.avgDuration,
    }))
    
    if (format === 'csv') {
      const headers = Object.keys(dataToExport[0]).join(',')
      const rows = dataToExport.map(row => Object.values(row).join(','))
      const csv = [headers, ...rows].join('\n')
      
      const blob = new Blob([csv], { type: 'text/csv' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `analytics-${formatDate(new Date(), 'yyyy-MM-dd')}.csv`
      a.click()
      URL.revokeObjectURL(url)
    } else {
      const json = JSON.stringify(dataToExport, null, 2)
      const blob = new Blob([json], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `analytics-${formatDate(new Date(), 'yyyy-MM-dd')}.json`
      a.click()
      URL.revokeObjectURL(url)
    }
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
                  <BreadcrumbPage>Analytics</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          </div>
        </header>
        <div className="flex flex-1 flex-col gap-4 p-4 pt-0">
          <div className="@container/main min-h-[100vh] flex-1 rounded-xl bg-muted/50 md:min-h-min">
            <div className="space-y-6 p-4 md:p-8 pt-6">
              {/* Header */}
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <h1 className="text-3xl font-bold">Analytics</h1>
                  <p className="text-muted-foreground">
                    System performance and job analytics
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => exportData('csv')}
                    className="flex items-center gap-2"
                  >
                    <Download className="h-4 w-4" />
                    Export CSV
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => exportData('json')}
                    className="flex items-center gap-2"
                  >
                    <Download className="h-4 w-4" />
                    Export JSON
                  </Button>
                </div>
              </div>

              {/* Filters */}
              <Card>
                <CardHeader>
                  <CardTitle className="text-lg">Filters</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="flex flex-col sm:flex-row gap-4">
                    <div className="flex-1">
                      <Label htmlFor="dateRange">Date Range</Label>
                      <Select value={dateRange} onValueChange={setDateRange}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select date range" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="7d">Last 7 days</SelectItem>
                          <SelectItem value="30d">Last 30 days</SelectItem>
                          <SelectItem value="90d">Last 90 days</SelectItem>
                          <SelectItem value="all">All time</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="flex-1">
                      <Label htmlFor="jobType">Job Type</Label>
                      <Select value={jobType} onValueChange={setJobType}>
                        <SelectTrigger>
                          <SelectValue placeholder="Select job type" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectItem value="all">All Types</SelectItem>
                          <SelectItem value="deep_crawl">Deep Crawl</SelectItem>
                          <SelectItem value="single_page">Single Page</SelectItem>
                          <SelectItem value="sitemap">Sitemap</SelectItem>
                        </SelectContent>
                      </Select>
                    </div>
                    <div className="flex-1">
                      <Label htmlFor="search">Search</Label>
                      <Input
                        id="search"
                        placeholder="Search jobs..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                      />
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Performance Metrics */}
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {performanceMetrics.map((metric, index) => {
                  const Icon = metric.icon
                  const isPositive = metric.trend === 'up'
                  const TrendIcon = isPositive ? TrendingUp : TrendingDown
                  
                  return (
                    <Card key={index}>
                      <CardContent className="p-6">
                        <div className="flex items-center justify-between">
                          <div className="flex items-center gap-2">
                            <Icon className="h-5 w-5 text-muted-foreground" />
                            <span className="text-sm font-medium text-muted-foreground">
                              {metric.title}
                            </span>
                          </div>
                          <Badge 
                            variant={isPositive ? 'default' : 'secondary'}
                            className={`flex items-center gap-1 ${
                              isPositive ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
                            }`}
                          >
                            <TrendIcon className="h-3 w-3" />
                            {metric.change}
                          </Badge>
                        </div>
                        <div className="mt-2">
                          <div className="text-2xl font-bold">{metric.value}</div>
                          <p className="text-xs text-muted-foreground mt-1">
                            {metric.description}
                          </p>
                        </div>
                      </CardContent>
                    </Card>
                  )
                })}
              </div>

              {/* Charts */}
              <Tabs defaultValue="overview" className="space-y-4">
                <TabsList>
                  <TabsTrigger value="overview">Overview</TabsTrigger>
                  <TabsTrigger value="performance">Performance</TabsTrigger>
                  <TabsTrigger value="status">Job Status</TabsTrigger>
                </TabsList>
                
                <TabsContent value="overview" className="space-y-4">
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle>Jobs Over Time</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ResponsiveContainer width="100%" height={300}>
                          <AreaChart data={filteredData}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="date" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Area 
                              type="monotone" 
                              dataKey="successful" 
                              stackId="1" 
                              stroke="#10b981" 
                              fill="#10b981" 
                              name="Successful"
                            />
                            <Area 
                              type="monotone" 
                              dataKey="failed" 
                              stackId="1" 
                              stroke="#ef4444" 
                              fill="#ef4444" 
                              name="Failed"
                            />
                          </AreaChart>
                        </ResponsiveContainer>
                      </CardContent>
                    </Card>
                    
                    <Card>
                      <CardHeader>
                        <CardTitle>Documents Extracted</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ResponsiveContainer width="100%" height={300}>
                          <LineChart data={filteredData}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="date" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Line 
                              type="monotone" 
                              dataKey="documents" 
                              stroke="#3b82f6" 
                              strokeWidth={2}
                              name="Documents"
                            />
                          </LineChart>
                        </ResponsiveContainer>
                      </CardContent>
                    </Card>
                  </div>
                </TabsContent>
                
                <TabsContent value="performance" className="space-y-4">
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle>Average Job Duration</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ResponsiveContainer width="100%" height={300}>
                          <BarChart data={filteredData}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="date" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Bar 
                              dataKey="avgDuration" 
                              fill="#8b5cf6" 
                              name="Duration (seconds)"
                            />
                          </BarChart>
                        </ResponsiveContainer>
                      </CardContent>
                    </Card>
                    
                    <Card>
                      <CardHeader>
                        <CardTitle>System Resource Usage</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ResponsiveContainer width="100%" height={300}>
                          <LineChart data={filteredData}>
                            <CartesianGrid strokeDasharray="3 3" />
                            <XAxis dataKey="date" />
                            <YAxis />
                            <Tooltip />
                            <Legend />
                            <Line 
                              type="monotone" 
                              dataKey="cpuUsage" 
                              stroke="#f59e0b" 
                              strokeWidth={2}
                              name="CPU Usage (%)"
                            />
                            <Line 
                              type="monotone" 
                              dataKey="memoryUsage" 
                              stroke="#06b6d4" 
                              strokeWidth={2}
                              name="Memory Usage (%)"
                            />
                          </LineChart>
                        </ResponsiveContainer>
                      </CardContent>
                    </Card>
                  </div>
                </TabsContent>
                
                <TabsContent value="status" className="space-y-4">
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                    <Card>
                      <CardHeader>
                        <CardTitle>Job Status Distribution</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <ResponsiveContainer width="100%" height={300}>
                          <PieChart>
                            <Pie
                              data={jobStatusData}
                              cx="50%"
                              cy="50%"
                              labelLine={false}
                              label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                              outerRadius={80}
                              fill="#8884d8"
                              dataKey="value"
                            >
                              {jobStatusData.map((entry, index) => (
                                <Cell key={`cell-${index}`} fill={entry.color} />
                              ))}
                            </Pie>
                            <Tooltip />
                          </PieChart>
                        </ResponsiveContainer>
                      </CardContent>
                    </Card>
                    
                    <Card>
                      <CardHeader>
                        <CardTitle>Status Summary</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="space-y-4">
                          {jobStatusData.map((status, index) => {
                            const getStatusIcon = (name: string) => {
                              switch (name.toLowerCase()) {
                                case 'completed': return CheckCircle
                                case 'running': return Activity
                                case 'failed': return XCircle
                                case 'queued': return AlertCircle
                                default: return Activity
                              }
                            }
                            
                            const StatusIcon = getStatusIcon(status.name)
                            
                            return (
                              <div key={index} className="flex items-center justify-between p-3 rounded-lg border">
                                <div className="flex items-center gap-3">
                                  <StatusIcon 
                                    className="h-5 w-5" 
                                    style={{ color: status.color }}
                                  />
                                  <span className="font-medium">{status.name}</span>
                                </div>
                                <div className="flex items-center gap-2">
                                  <span className="text-2xl font-bold">{status.value}</span>
                                  <div 
                                    className="w-3 h-3 rounded-full" 
                                    style={{ backgroundColor: status.color }}
                                  />
                                </div>
                              </div>
                            )
                          })}
                        </div>
                      </CardContent>
                    </Card>
                  </div>
                </TabsContent>
              </Tabs>
            </div>
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}