import React from 'react'

export interface ExportOptions {
  format: 'csv' | 'excel' | 'json'
  includeMetadata: boolean
  includeValidationDetails: boolean
  aggregateMetadata: boolean
}

export interface ExportFilter {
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

export interface ScheduledExportOptions {
  name: string
  scheduleCron: string
  notificationEmail?: string
}

interface ExportDialogProps {
  isOpen: boolean
  onClose: () => void
  documentIds?: string[]
  onExport: (options: ExportOptions, filter?: ExportFilter, scheduled?: ScheduledExportOptions) => Promise<void>
  availableFilters?: {
    filingTypes: string[]
    periodTypes: string[]
    currencies: string[]
    languages: string[]
    companies: string[]
    tickers: string[]
    dateRange: { minDate?: string; maxDate?: string }
  }
}

const ExportDialogSimple: React.FC<ExportDialogProps> = ({
  isOpen,
  onClose,
  documentIds = [],
  onExport,
  availableFilters
}) => {
  if (!isOpen) return null

  const handleExport = async () => {
    const options: ExportOptions = {
      format: 'excel',
      includeMetadata: true,
      includeValidationDetails: true,
      aggregateMetadata: true
    }
    
    await onExport(options)
    onClose()
  }

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
      <div className="bg-white p-6 rounded-lg max-w-md w-full mx-4">
        <h3 className="text-lg font-semibold mb-4">Export Financial Data</h3>
        <p className="mb-4">Export {documentIds.length} document(s) in Excel format</p>
        <div className="flex space-x-2">
          <button 
            onClick={handleExport}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            Export
          </button>
          <button 
            onClick={onClose}
            className="px-4 py-2 bg-gray-200 rounded hover:bg-gray-300"
          >
            Cancel
          </button>
        </div>
      </div>
    </div>
  )
}

export default ExportDialogSimple