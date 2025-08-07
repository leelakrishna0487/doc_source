import React from 'react'
import { JobStatus } from '@/types/job'

export interface StatusBadgeProps {
  status: JobStatus | string
  className?: string
}

const getStatusConfig = (status: JobStatus | string) => {
  switch (status) {
    case JobStatus.PENDING:
    case 'pending':
      return {
        label: 'Pending',
        className: 'bg-yellow-100 text-yellow-800 border-yellow-200',
        icon: '⏳'
      }
    case JobStatus.RUNNING:
    case 'running':
      return {
        label: 'Running',
        className: 'bg-blue-100 text-blue-800 border-blue-200',
        icon: '🔄'
      }
    case JobStatus.COMPLETED:
    case 'completed':
      return {
        label: 'Completed',
        className: 'bg-green-100 text-green-800 border-green-200',
        icon: '✅'
      }
    case JobStatus.FAILED:
    case 'failed':
      return {
        label: 'Failed',
        className: 'bg-red-100 text-red-800 border-red-200',
        icon: '❌'
      }
    case JobStatus.CANCELLED:
    case 'cancelled':
      return {
        label: 'Cancelled',
        className: 'bg-gray-100 text-gray-800 border-gray-200',
        icon: '🚫'
      }
    case JobStatus.SCHEDULED:
    case 'scheduled':
      return {
        label: 'Scheduled',
        className: 'bg-purple-100 text-purple-800 border-purple-200',
        icon: '📅'
      }
    default:
      return {
        label: status,
        className: 'bg-gray-100 text-gray-800 border-gray-200',
        icon: '❓'
      }
  }
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, className = '' }) => {
  const config = getStatusConfig(status)
  
  return (
    <span
      className={`inline-flex items-center gap-1 px-2 py-1 text-xs font-medium rounded-full border ${config.className} ${className}`}
      title={`Status: ${config.label}`}
    >
      <span className="text-xs">{config.icon}</span>
      {config.label}
    </span>
  )
}