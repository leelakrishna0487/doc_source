import React from 'react'
import { StatusBadge } from './StatusBadge'
import type { Job } from '@/types/job'

export interface JobCardProps {
  job: Job
  onClick?: (job: Job) => void
}

const getJobTypeLabel = (type: string) => {
  switch (type) {
    case 'deep_crawl':
      return 'Deep Crawl'
    case 'single_page':
      return 'Single Page'
    case 'pdf_extraction':
      return 'PDF Extraction'
    default:
      return type
  }
}

const getPriorityColor = (priority: string) => {
  switch (priority) {
    case 'urgent':
      return 'text-red-600'
    case 'high':
      return 'text-orange-600'
    case 'normal':
      return 'text-blue-600'
    case 'low':
      return 'text-gray-600'
    default:
      return 'text-gray-600'
  }
}

export const JobCard: React.FC<JobCardProps> = ({ job, onClick }) => {
  const handleClick = () => {
    onClick?.(job)
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault()
      handleClick()
    }
  }

  return (
    <div
      className="bg-card border border-border rounded-lg p-4 shadow-sm hover:shadow-md cursor-pointer transition-all duration-200 hover:border-accent/50"
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      tabIndex={0}
      role="button"
      aria-label={`View job ${job.job_name}`}
    >
      {/* Header with name and status */}
      <div className="flex items-start justify-between mb-2">
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-lg truncate" title={job.job_name}>
            {job.job_name}
          </h3>
          <div className="flex items-center gap-2 mt-1">
            <span className="text-xs bg-muted px-2 py-1 rounded">
              {getJobTypeLabel(job.job_type)}
            </span>
            <span className={`text-xs font-medium ${getPriorityColor(job.priority)}`}>
              {job.priority.toUpperCase()}
            </span>
          </div>
        </div>
        <StatusBadge status={job.status} />
      </div>

      {/* Description */}
      {job.description && (
        <p className="text-sm text-muted-foreground line-clamp-2 mb-3">
          {job.description}
        </p>
      )}

      {/* URLs count */}
      <div className="flex items-center gap-4 mb-3 text-xs text-muted-foreground">
        <span>
          📄 {job.urls.length} URL{job.urls.length !== 1 ? 's' : ''}
        </span>
        {job.metadata.total_runs > 0 && (
          <span>
            🔄 {job.metadata.total_runs} run{job.metadata.total_runs !== 1 ? 's' : ''}
          </span>
        )}
      </div>

      {/* Timestamps */}
      <div className="space-y-1 text-xs text-muted-foreground">
        <div className="flex justify-between">
          <span>Created:</span>
          <span>{new Date(job.created_at).toLocaleDateString()}</span>
        </div>
        {job.metadata.last_run && (
          <div className="flex justify-between">
            <span>Last run:</span>
            <span>{new Date(job.metadata.last_run).toLocaleDateString()}</span>
          </div>
        )}
        {job.metadata.next_run && (
          <div className="flex justify-between">
            <span>Next run:</span>
            <span>{new Date(job.metadata.next_run).toLocaleDateString()}</span>
          </div>
        )}
      </div>

      {/* Progress indicator for running jobs */}
      {job.status === 'running' && (
        <div className="mt-3 pt-3 border-t border-border">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse" />
            <span className="text-xs text-blue-600">Processing...</span>
          </div>
        </div>
      )}

      {/* Success rate for completed jobs */}
      {job.metadata.total_runs > 0 && job.status !== 'running' && (
        <div className="mt-3 pt-3 border-t border-border">
          <div className="flex justify-between items-center text-xs">
            <span className="text-muted-foreground">Success Rate:</span>
            <span className="font-medium">
              {job.metadata.total_runs > 0 
                ? `${Math.round((job.metadata.successful_runs / job.metadata.total_runs) * 100)}%`
                : 'N/A'
              }
            </span>
          </div>
        </div>
      )}
    </div>
  )
}
