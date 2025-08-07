import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { StatusBadge } from '../StatusBadge'
import { JobStatus } from '@/types/job'

describe('StatusBadge', () => {
  it('renders pending status correctly', () => {
    render(<StatusBadge status={JobStatus.PENDING} />)
    
    expect(screen.getByText('Pending')).toBeInTheDocument()
    expect(screen.getByText('⏳')).toBeInTheDocument()
  })

  it('renders running status correctly', () => {
    render(<StatusBadge status={JobStatus.RUNNING} />)
    
    expect(screen.getByText('Running')).toBeInTheDocument()
    expect(screen.getByText('🔄')).toBeInTheDocument()
  })

  it('renders completed status correctly', () => {
    render(<StatusBadge status={JobStatus.COMPLETED} />)
    
    expect(screen.getByText('Completed')).toBeInTheDocument()
    expect(screen.getByText('✅')).toBeInTheDocument()
  })

  it('renders failed status correctly', () => {
    render(<StatusBadge status={JobStatus.FAILED} />)
    
    expect(screen.getByText('Failed')).toBeInTheDocument()
    expect(screen.getByText('❌')).toBeInTheDocument()
  })

  it('renders cancelled status correctly', () => {
    render(<StatusBadge status={JobStatus.CANCELLED} />)
    
    expect(screen.getByText('Cancelled')).toBeInTheDocument()
    expect(screen.getByText('🚫')).toBeInTheDocument()
  })

  it('renders scheduled status correctly', () => {
    render(<StatusBadge status={JobStatus.SCHEDULED} />)
    
    expect(screen.getByText('Scheduled')).toBeInTheDocument()
    expect(screen.getByText('📅')).toBeInTheDocument()
  })

  it('renders unknown status correctly', () => {
    render(<StatusBadge status="unknown" />)
    
    expect(screen.getByText('unknown')).toBeInTheDocument()
    expect(screen.getByText('❓')).toBeInTheDocument()
  })

  it('applies custom className', () => {
    const { container } = render(<StatusBadge status={JobStatus.PENDING} className="custom-class" />)
    
    expect(container.firstChild).toHaveClass('custom-class')
  })

  it('has correct title attribute', () => {
    render(<StatusBadge status={JobStatus.RUNNING} />)
    
    const badge = screen.getByTitle('Status: Running')
    expect(badge).toBeInTheDocument()
  })
})