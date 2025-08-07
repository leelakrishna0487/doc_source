import React, { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { 
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from '@/components/ui/tabs'
import { 
  IconActivity,
  IconClock,
  IconCheck,
  IconX,
  IconRefresh,
  IconEye,
  IconAlertTriangle,
  IconFileText,
  IconBrain,
  IconDatabase,
  IconShieldCheck
} from '@tabler/icons-react'
import type { DocumentMetadata, DocumentUploadProgress } from '@/types/document'

interface ProcessingStatusMonitorProps {
  documents: DocumentMetadata[]
  uploadProgress: DocumentUploadProgress[]
  onRetryProcessing?: (documentId: string) => void
  className?: string
}

interface ProcessingPhase {
  id: string
  name: string
  description: string
  icon: React.ReactNode
  status: 'pending' | 'active' | 'completed' | 'error'
  progress: number
  duration?: number
  error?: string
}

interface ProcessingJob {
  documentId: string
  documentName: string
  startTime: string
  phases: ProcessingPhase[]
  overallProgress: number
  status: 'running' | 'completed' | 'failed'
  logs: string[]
}

const ProcessingStatusMonitor: React.FC<ProcessingStatusMonitorProps> = ({
  documents,
  uploadProgress,
  onRetryProcessing,
  className
}) => {
  const [processingJobs, setProcessingJobs] = useState<ProcessingJob[]>([])
  const [, setSelectedJob] = useState<ProcessingJob | null>(null)
  const [isMonitoring, setIsMonitoring] = useState(true)
  const [isConnected] = useState(true) // Mock connection status
  const [lastMessage] = useState<string | null>(null) // Mock message

  // Initialize processing jobs from documents
  useEffect(() => {
    const activeDocuments = documents.filter(doc => 
      doc.status === 'processing' || uploadProgress.some(p => p.fileId === doc.id)
    )

    const jobs: ProcessingJob[] = activeDocuments.map(doc => {
      const progress = uploadProgress.find(p => p.fileId === doc.id)
      
      return {
        documentId: doc.id,
        documentName: doc.name,
        startTime: doc.uploadedAt,
        overallProgress: progress?.progress || 0,
        status: doc.status === 'completed' ? 'completed' : 
                doc.status === 'failed' ? 'failed' : 'running',
        phases: [
          {
            id: 'upload',
            name: 'File Upload',
            description: 'Uploading document to server',
            icon: <IconFileText className="h-4 w-4" />,
            status: progress?.status === 'uploading' ? 'active' : 
                   progress?.progress === 100 ? 'completed' : 'pending',
            progress: progress?.status === 'uploading' ? progress.progress : 
                     progress?.progress === 100 ? 100 : 0
          },
          {
            id: 'extraction',
            name: 'Text Extraction',
            description: 'Extracting text content from document',
            icon: <IconBrain className="h-4 w-4" />,
            status: progress?.status === 'processing' && progress.progress > 20 ? 'active' :
                   doc.status === 'completed' ? 'completed' : 'pending',
            progress: progress?.status === 'processing' ? Math.min(progress.progress, 60) : 
                     doc.status === 'completed' ? 100 : 0
          },
          {
            id: 'embedding',
            name: 'Vector Embedding',
            description: 'Generating vector embeddings for semantic search',
            icon: <IconDatabase className="h-4 w-4" />,
            status: progress?.status === 'processing' && progress.progress > 60 ? 'active' :
                   doc.status === 'completed' ? 'completed' : 'pending',
            progress: progress?.status === 'processing' ? Math.min(progress.progress, 90) : 
                     doc.status === 'completed' ? 100 : 0
          },
          {
            id: 'validation',
            name: 'Data Validation',
            description: 'Validating extracted financial data',
            icon: <IconShieldCheck className="h-4 w-4" />,
            status: doc.status === 'completed' ? 'completed' : 
                   progress?.status === 'processing' && progress.progress > 90 ? 'active' : 'pending',
            progress: doc.status === 'completed' ? 100 : 0
          }
        ],
        logs: doc.processingLogs || [
          `${new Date().toLocaleTimeString()} - Document upload initiated`,
          `${new Date().toLocaleTimeString()} - File validation completed`,
          ...(progress?.status === 'processing' ? [
            `${new Date().toLocaleTimeString()} - Text extraction started`,
            `${new Date().toLocaleTimeString()} - Processing financial data...`
          ] : []),
          ...(doc.status === 'completed' ? [
            `${new Date().toLocaleTimeString()} - Processing completed successfully`
          ] : [])
        ]
      }
    })

    setProcessingJobs(jobs)
  }, [documents, uploadProgress])

  // Handle WebSocket messages for real-time updates (mock implementation)
  useEffect(() => {
    if (lastMessage) {
      try {
        const update = JSON.parse(lastMessage)
        
        setProcessingJobs(prev => 
          prev.map(job => 
            job.documentId === update.documentId 
              ? { ...job, ...update }
              : job
          )
        )
      } catch (error) {
        console.error('Failed to parse WebSocket message:', error)
      }
    }
  }, [lastMessage])

  const getPhaseStatusIcon = (status: ProcessingPhase['status']) => {
    switch (status) {
      case 'completed':
        return <IconCheck className="h-4 w-4 text-green-500" />
      case 'active':
        return <IconActivity className="h-4 w-4 text-blue-500 animate-pulse" />
      case 'error':
        return <IconX className="h-4 w-4 text-red-500" />
      default:
        return <IconClock className="h-4 w-4 text-gray-400" />
    }
  }

  const getJobStatusBadge = (status: ProcessingJob['status']) => {
    switch (status) {
      case 'completed':
        return <Badge className="bg-green-500">Completed</Badge>
      case 'failed':
        return <Badge variant="destructive">Failed</Badge>
      default:
        return <Badge variant="secondary">Processing</Badge>
    }
  }

  const formatDuration = (startTime: string) => {
    const start = new Date(startTime)
    const now = new Date()
    const diff = now.getTime() - start.getTime()
    const minutes = Math.floor(diff / 60000)
    const seconds = Math.floor((diff % 60000) / 1000)
    
    if (minutes > 0) {
      return `${minutes}m ${seconds}s`
    }
    return `${seconds}s`
  }

  const activeJobs = processingJobs.filter(job => job.status === 'running')
  const completedJobs = processingJobs.filter(job => job.status === 'completed')
  const failedJobs = processingJobs.filter(job => job.status === 'failed')

  return (
    <Card className={className}>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center space-x-2">
            <IconActivity className="h-5 w-5" />
            <span>Processing Status Monitor</span>
            {!isConnected && (
              <Badge variant="outline" className="text-yellow-600">
                <IconAlertTriangle className="h-3 w-3 mr-1" />
                Offline
              </Badge>
            )}
          </CardTitle>
          <div className="flex items-center space-x-2">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setIsMonitoring(!isMonitoring)}
            >
              {isMonitoring ? 'Pause' : 'Resume'}
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => window.location.reload()}
            >
              <IconRefresh className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </CardHeader>
      <CardContent>
        <Tabs defaultValue="active" className="space-y-4">
          <TabsList className="grid w-full grid-cols-3">
            <TabsTrigger value="active" className="flex items-center space-x-2">
              <span>Active</span>
              {activeJobs.length > 0 && (
                <Badge variant="secondary" className="ml-1">
                  {activeJobs.length}
                </Badge>
              )}
            </TabsTrigger>
            <TabsTrigger value="completed" className="flex items-center space-x-2">
              <span>Completed</span>
              {completedJobs.length > 0 && (
                <Badge variant="secondary" className="ml-1">
                  {completedJobs.length}
                </Badge>
              )}
            </TabsTrigger>
            <TabsTrigger value="failed" className="flex items-center space-x-2">
              <span>Failed</span>
              {failedJobs.length > 0 && (
                <Badge variant="destructive" className="ml-1">
                  {failedJobs.length}
                </Badge>
              )}
            </TabsTrigger>
          </TabsList>

          <TabsContent value="active" className="space-y-4">
            {activeJobs.length > 0 ? (
              activeJobs.map((job) => (
                <Card key={job.documentId} className="border-l-4 border-l-blue-500">
                  <CardContent className="pt-4">
                    <div className="flex items-center justify-between mb-4">
                      <div>
                        <h4 className="font-medium">{job.documentName}</h4>
                        <p className="text-sm text-muted-foreground">
                          Processing for {formatDuration(job.startTime)}
                        </p>
                      </div>
                      <div className="flex items-center space-x-2">
                        {getJobStatusBadge(job.status)}
                        <Dialog>
                          <DialogTrigger asChild>
                            <Button
                              variant="outline"
                              size="sm"
                              onClick={() => setSelectedJob(job)}
                            >
                              <IconEye className="h-4 w-4" />
                            </Button>
                          </DialogTrigger>
                          <DialogContent className="max-w-2xl">
                            <DialogHeader>
                              <DialogTitle>Processing Details: {job.documentName}</DialogTitle>
                            </DialogHeader>
                            <div className="space-y-4">
                              <div className="space-y-3">
                                {job.phases.map((phase) => (
                                  <div key={phase.id} className="flex items-center space-x-3">
                                    {getPhaseStatusIcon(phase.status)}
                                    <div className="flex-1">
                                      <div className="flex items-center justify-between">
                                        <span className="font-medium">{phase.name}</span>
                                        <span className="text-sm text-muted-foreground">
                                          {phase.progress}%
                                        </span>
                                      </div>
                                      <p className="text-sm text-muted-foreground">
                                        {phase.description}
                                      </p>
                                      <Progress value={phase.progress} className="mt-1" />
                                    </div>
                                  </div>
                                ))}
                              </div>
                              
                              <div className="border-t pt-4">
                                <h5 className="font-medium mb-2">Processing Logs</h5>
                                <div className="bg-muted rounded-lg p-3 max-h-40 overflow-y-auto">
                                  {job.logs.map((log, index) => (
                                    <p key={index} className="text-sm font-mono">
                                      {log}
                                    </p>
                                  ))}
                                </div>
                              </div>
                            </div>
                          </DialogContent>
                        </Dialog>
                      </div>
                    </div>
                    
                    <div className="space-y-2">
                      <div className="flex items-center justify-between text-sm">
                        <span>Overall Progress</span>
                        <span>{job.overallProgress}%</span>
                      </div>
                      <Progress value={job.overallProgress} />
                    </div>
                    
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-4">
                      {job.phases.map((phase) => (
                        <div key={phase.id} className="flex items-center space-x-2 text-sm">
                          {getPhaseStatusIcon(phase.status)}
                          <span className={phase.status === 'active' ? 'font-medium' : ''}>
                            {phase.name}
                          </span>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              ))
            ) : (
              <div className="text-center py-8">
                <IconActivity className="mx-auto h-12 w-12 text-muted-foreground/50 mb-4" />
                <p className="text-lg font-medium text-muted-foreground mb-2">
                  No active processing jobs
                </p>
                <p className="text-sm text-muted-foreground">
                  Upload documents to see processing status here
                </p>
              </div>
            )}
          </TabsContent>

          <TabsContent value="completed" className="space-y-4">
            {completedJobs.length > 0 ? (
              completedJobs.map((job) => (
                <Card key={job.documentId} className="border-l-4 border-l-green-500">
                  <CardContent className="pt-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="font-medium">{job.documentName}</h4>
                        <p className="text-sm text-muted-foreground">
                          Completed in {formatDuration(job.startTime)}
                        </p>
                      </div>
                      <div className="flex items-center space-x-2">
                        {getJobStatusBadge(job.status)}
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => setSelectedJob(job)}
                        >
                          <IconEye className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))
            ) : (
              <div className="text-center py-8">
                <IconCheck className="mx-auto h-12 w-12 text-muted-foreground/50 mb-4" />
                <p className="text-lg font-medium text-muted-foreground mb-2">
                  No completed jobs yet
                </p>
                <p className="text-sm text-muted-foreground">
                  Completed processing jobs will appear here
                </p>
              </div>
            )}
          </TabsContent>

          <TabsContent value="failed" className="space-y-4">
            {failedJobs.length > 0 ? (
              failedJobs.map((job) => (
                <Card key={job.documentId} className="border-l-4 border-l-red-500">
                  <CardContent className="pt-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <h4 className="font-medium">{job.documentName}</h4>
                        <p className="text-sm text-muted-foreground">
                          Failed after {formatDuration(job.startTime)}
                        </p>
                      </div>
                      <div className="flex items-center space-x-2">
                        {getJobStatusBadge(job.status)}
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => onRetryProcessing?.(job.documentId)}
                        >
                          <IconRefresh className="h-4 w-4 mr-2" />
                          Retry
                        </Button>
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => setSelectedJob(job)}
                        >
                          <IconEye className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))
            ) : (
              <div className="text-center py-8">
                <IconX className="mx-auto h-12 w-12 text-muted-foreground/50 mb-4" />
                <p className="text-lg font-medium text-muted-foreground mb-2">
                  No failed jobs
                </p>
                <p className="text-sm text-muted-foreground">
                  Failed processing jobs will appear here
                </p>
              </div>
            )}
          </TabsContent>
        </Tabs>
      </CardContent>
    </Card>
  )
}

export default ProcessingStatusMonitor