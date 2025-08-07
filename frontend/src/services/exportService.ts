import { apiService } from './api'
import type { ExportOptions, ExportFilter, ScheduledExportOptions } from '@/components/DocIQ/ExportDialogSimple'

export interface ExportRequest {
  documentIds: string[]
  format: string
  includeMetadata: boolean
  includeValidationDetails: boolean
  aggregateMetadata: boolean
}

export interface BatchExportRequest {
  format: string
  includeMetadata: boolean
  aggregateMetadata: boolean
  filingTypes?: string[]
  periodTypes?: string[]
  languages?: string[]
  currencies?: string[]
  dateRangeStart?: string
  dateRangeEnd?: string
  amendmentStatus?: boolean
  preliminaryStatus?: boolean
  auditStatus?: boolean
  companyTickers?: string[]
  confidenceThreshold?: number
}

export interface ScheduledExportRequest {
  name: string
  format: string
  scheduleCron: string
  filterCriteria: BatchExportRequest
  notificationEmail?: string
}

export interface ExportStatus {
  exportId: string
  status: string
  createdAt: string
  completedAt?: string
  documentCount?: number
  fileSizeBytes?: number
  downloadUrl?: string
  errorMessage?: string
}

export interface ScheduledExport {
  scheduleId: string
  name: string
  format: string
  scheduleCron: string
  createdAt: string
  lastRun?: string
  nextRun?: string
  isActive: boolean
}

export interface ExportFormat {
  format: string
  description: string
  supportsBatch: boolean
  supportsMetadata: boolean
  fileExtension: string
}

export interface FilterOptions {
  filingTypes: string[]
  periodTypes: string[]
  currencies: string[]
  availableLanguages: string[]
  availableCompanies: string[]
  availableTickers: string[]
  dateRange: {
    minDate?: string
    maxDate?: string
  }
  confidenceRange: {
    min: number
    max: number
  }
}

class ExportService {
  /**
   * Export a single document
   */
  async exportSingleDocument(
    documentId: string,
    format: string,
    includeMetadata: boolean = true,
    includeValidationDetails: boolean = true
  ): Promise<Blob> {
    const params = new URLSearchParams({
      format,
      include_metadata: includeMetadata.toString(),
      include_validation_details: includeValidationDetails.toString()
    })

    const response = await fetch(`/api/dociq/export/single/${documentId}?${params}`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${apiService.getToken()}`,
      }
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Export failed' }))
      throw new Error(error.detail || 'Export failed')
    }

    return response.blob()
  }

  /**
   * Export multiple documents
   */
  async exportBatchDocuments(request: ExportRequest): Promise<Blob> {
    const response = await fetch('/api/dociq/export/batch', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${apiService.getToken()}`,
      },
      body: JSON.stringify({
        document_ids: request.documentIds,
        format: request.format,
        include_metadata: request.includeMetadata,
        include_validation_details: request.includeValidationDetails,
        aggregate_metadata: request.aggregateMetadata
      })
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Batch export failed' }))
      throw new Error(error.detail || 'Batch export failed')
    }

    return response.blob()
  }

  /**
   * Export documents with filtering
   */
  async exportFilteredDocuments(request: BatchExportRequest): Promise<Blob> {
    const response = await fetch('/api/dociq/export/filtered', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${apiService.getToken()}`,
      },
      body: JSON.stringify({
        format: request.format,
        include_metadata: request.includeMetadata,
        aggregate_metadata: request.aggregateMetadata,
        filing_types: request.filingTypes,
        period_types: request.periodTypes,
        languages: request.languages,
        currencies: request.currencies,
        date_range_start: request.dateRangeStart,
        date_range_end: request.dateRangeEnd,
        amendment_status: request.amendmentStatus,
        preliminary_status: request.preliminaryStatus,
        audit_status: request.auditStatus,
        company_tickers: request.companyTickers,
        confidence_threshold: request.confidenceThreshold
      })
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Filtered export failed' }))
      throw new Error(error.detail || 'Filtered export failed')
    }

    return response.blob()
  }

  /**
   * Create a scheduled export
   */
  async createScheduledExport(request: ScheduledExportRequest): Promise<{ scheduleId: string; status: string; nextRun: string; createdAt: string }> {
    const response = await apiService.post('/dociq/export/schedule', {
      name: request.name,
      format: request.format,
      schedule_cron: request.scheduleCron,
      filter_criteria: request.filterCriteria,
      notification_email: request.notificationEmail
    })

    return response.data
  }

  /**
   * Get all scheduled exports
   */
  async getScheduledExports(): Promise<ScheduledExport[]> {
    const response = await apiService.get('/dociq/export/schedules')
    return response.data.schedules
  }

  /**
   * Delete a scheduled export
   */
  async deleteScheduledExport(scheduleId: string): Promise<{ scheduleId: string; status: string; deletedAt: string }> {
    const response = await apiService.delete(`/dociq/export/schedule/${scheduleId}`)
    return response.data
  }

  /**
   * Get export status
   */
  async getExportStatus(exportId: string): Promise<ExportStatus> {
    const response = await apiService.get(`/dociq/export/status/${exportId}`)
    return response.data
  }

  /**
   * Get supported export formats
   */
  async getSupportedFormats(): Promise<ExportFormat[]> {
    const response = await apiService.get('/dociq/export/formats')
    return response.data.formats
  }

  /**
   * Get available filter options
   */
  async getFilterOptions(): Promise<FilterOptions> {
    const response = await apiService.get('/dociq/export/filters')
    return response.data
  }

  /**
   * Download exported file
   */
  downloadBlob(blob: Blob, filename: string): void {
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = filename
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  }

  /**
   * Get filename for export
   */
  getExportFilename(format: string, documentIds?: string[], isScheduled: boolean = false): string {
    const timestamp = new Date().toISOString().slice(0, 19).replace(/[:-]/g, '')
    const prefix = isScheduled ? 'scheduled_export' : 'dociq_export'
    
    if (documentIds && documentIds.length === 1) {
      return `${prefix}_${documentIds[0].slice(0, 8)}_${timestamp}.${this.getFileExtension(format)}`
    } else if (documentIds && documentIds.length > 1) {
      return `${prefix}_${documentIds.length}_docs_${timestamp}.${this.getFileExtension(format)}`
    } else {
      return `${prefix}_all_${timestamp}.${this.getFileExtension(format)}`
    }
  }

  /**
   * Get file extension for format
   */
  private getFileExtension(format: string): string {
    const extensions = {
      csv: 'csv',
      excel: 'xlsx',
      json: 'json'
    }
    return extensions[format as keyof typeof extensions] || 'bin'
  }

  /**
   * Handle export with comprehensive options
   */
  async handleExport(
    options: ExportOptions,
    documentIds: string[] = [],
    filter?: ExportFilter,
    scheduled?: ScheduledExportOptions
  ): Promise<void> {
    try {
      if (scheduled) {
        // Create scheduled export
        const filterCriteria: BatchExportRequest = {
          format: options.format,
          includeMetadata: options.includeMetadata,
          aggregateMetadata: options.aggregateMetadata,
          filingTypes: filter?.filingTypes,
          periodTypes: filter?.periodTypes,
          languages: filter?.languages,
          currencies: filter?.currencies,
          dateRangeStart: filter?.dateRangeStart,
          dateRangeEnd: filter?.dateRangeEnd,
          amendmentStatus: filter?.amendmentStatus,
          preliminaryStatus: filter?.preliminaryStatus,
          auditStatus: filter?.auditStatus,
          companyTickers: filter?.companyTickers,
          confidenceThreshold: filter?.confidenceThreshold
        }

        await this.createScheduledExport({
          name: scheduled.name,
          format: options.format,
          scheduleCron: scheduled.scheduleCron,
          filterCriteria,
          notificationEmail: scheduled.notificationEmail
        })
      } else {
        // Immediate export
        let blob: Blob

        if (documentIds.length === 1 && !filter) {
          // Single document export
          blob = await this.exportSingleDocument(
            documentIds[0],
            options.format,
            options.includeMetadata,
            options.includeValidationDetails
          )
        } else if (documentIds.length > 0 && !filter) {
          // Batch export of specific documents
          blob = await this.exportBatchDocuments({
            documentIds,
            format: options.format,
            includeMetadata: options.includeMetadata,
            includeValidationDetails: options.includeValidationDetails,
            aggregateMetadata: options.aggregateMetadata
          })
        } else {
          // Filtered export
          blob = await this.exportFilteredDocuments({
            format: options.format,
            includeMetadata: options.includeMetadata,
            aggregateMetadata: options.aggregateMetadata,
            filingTypes: filter?.filingTypes,
            periodTypes: filter?.periodTypes,
            languages: filter?.languages,
            currencies: filter?.currencies,
            dateRangeStart: filter?.dateRangeStart,
            dateRangeEnd: filter?.dateRangeEnd,
            amendmentStatus: filter?.amendmentStatus,
            preliminaryStatus: filter?.preliminaryStatus,
            auditStatus: filter?.auditStatus,
            companyTickers: filter?.companyTickers,
            confidenceThreshold: filter?.confidenceThreshold
          })
        }

        // Download the file
        const filename = this.getExportFilename(options.format, documentIds)
        this.downloadBlob(blob, filename)
      }
    } catch (error) {
      console.error('Export failed:', error)
      throw error
    }
  }
}

export const exportService = new ExportService()