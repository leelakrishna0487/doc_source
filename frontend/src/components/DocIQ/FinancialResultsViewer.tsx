import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Separator } from '@/components/ui/separator'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { 
  IconFileText, 
  IconDownload, 
  IconFilter, 
  IconSortAscending, 
  IconCalendar,
  IconBuilding,
  IconCurrency,
  IconFlag,
  IconCheck,
  IconAlertTriangle,
  IconX
} from '@tabler/icons-react'
import BalanceSheetViewer from './BalanceSheetViewer'
import IncomeStatementViewer from './IncomeStatementViewer'
import CashFlowViewer from './CashFlowViewer'
import MetadataViewer from './MetadataViewer'
import ValidationStatusIndicator from './ValidationStatusIndicator'
import ExportDialogSimple from './ExportDialogSimple'
import type { ExportOptions, ExportFilter, ScheduledExportOptions } from './ExportDialogSimple'

export interface FinancialResultsData {
  document_id: string
  extraction_id: string
  document_metadata: {
    document_title?: string
    company_name?: string
    company_ticker?: string
    filing_date?: string
    filing_type?: string
    period_ended_on?: string
    period_type?: string
    language: string
    currency_presentation?: string
    preliminary_flag: boolean
    amendment_flag: boolean
    audit_report_indicator: boolean
    confidence_score?: number
    quality_score?: number
    validation_errors: string[]
    validation_warnings: string[]
  }
  balance_sheet?: any
  income_statement?: any
  cash_flow_statement?: unknown
  extraction_metadata: {
    overall_confidence_score?: number
    validation_passed: boolean
    critical_issues_count: number
    error_issues_count: number
    warning_issues_count: number
    extraction_duration_seconds?: number
    model_used: string
  }
  status: string
  created_at: string
}

interface FinancialResultsViewerProps {
  data: FinancialResultsData
  onExport?: (options: ExportOptions, filter?: ExportFilter, scheduled?: ScheduledExportOptions) => Promise<void>
  onSourceDocumentView?: (documentId: string) => void
  className?: string
}

const FinancialResultsViewer: React.FC<FinancialResultsViewerProps> = ({
  data,
  onExport,
  onSourceDocumentView,
  className = ''
}) => {
  const [activeTab, setActiveTab] = useState('balance-sheet')
  const [showMetadata, setShowMetadata] = useState(false)
  const [showExportDialog, setShowExportDialog] = useState(false)

  const getStatusBadge = (status: string) => {
    switch (status.toLowerCase()) {
      case 'completed':
        return <Badge variant="default" className="bg-green-100 text-green-800"><IconCheck className="w-3 h-3 mr-1" />Completed</Badge>
      case 'processing':
        return <Badge variant="secondary"><IconCalendar className="w-3 h-3 mr-1" />Processing</Badge>
      case 'failed':
        return <Badge variant="destructive"><IconX className="w-3 h-3 mr-1" />Failed</Badge>
      default:
        return <Badge variant="outline">{status}</Badge>
    }
  }

  const getFilingTypeBadge = (filingType?: string) => {
    if (!filingType) return null
    
    const colors = {
      '10-K': 'bg-blue-100 text-blue-800',
      '10-Q': 'bg-purple-100 text-purple-800',
      '6-K': 'bg-orange-100 text-orange-800',
      'annual_report': 'bg-green-100 text-green-800',
      'quarterly_report': 'bg-yellow-100 text-yellow-800'
    }
    
    return (
      <Badge variant="outline" className={colors[filingType as keyof typeof colors] || ''}>
        {filingType}
      </Badge>
    )
  }

  const hasValidationIssues = () => {
    return (
      data.extraction_metadata.critical_issues_count > 0 ||
      data.extraction_metadata.error_issues_count > 0 ||
      data.document_metadata.validation_errors.length > 0
    )
  }

  const hasWarnings = () => {
    return (
      data.extraction_metadata.warning_issues_count > 0 ||
      data.document_metadata.validation_warnings.length > 0
    )
  }

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Header Section */}
      <Card>
        <CardHeader>
          <div className="flex items-start justify-between">
            <div className="space-y-2">
              <div className="flex items-center space-x-2">
                <IconFileText className="h-5 w-5 text-muted-foreground" />
                <CardTitle className="text-xl">
                  {data.document_metadata.document_title || 'Financial Document'}
                </CardTitle>
                {getStatusBadge(data.status)}
              </div>
              
              <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                {data.document_metadata.company_name && (
                  <div className="flex items-center space-x-1">
                    <IconBuilding className="h-4 w-4" />
                    <span>{data.document_metadata.company_name}</span>
                    {data.document_metadata.company_ticker && (
                      <Badge variant="outline" className="ml-1">
                        {data.document_metadata.company_ticker}
                      </Badge>
                    )}
                  </div>
                )}
                
                {data.document_metadata.filing_date && (
                  <div className="flex items-center space-x-1">
                    <IconCalendar className="h-4 w-4" />
                    <span>{new Date(data.document_metadata.filing_date).toLocaleDateString()}</span>
                  </div>
                )}
                
                {data.document_metadata.currency_presentation && (
                  <div className="flex items-center space-x-1">
                    <IconCurrency className="h-4 w-4" />
                    <span>{data.document_metadata.currency_presentation}</span>
                  </div>
                )}
              </div>
              
              <div className="flex items-center space-x-2">
                {getFilingTypeBadge(data.document_metadata.filing_type)}
                
                {data.document_metadata.preliminary_flag && (
                  <Badge variant="outline" className="bg-yellow-100 text-yellow-800">
                    <IconFlag className="w-3 h-3 mr-1" />
                    Preliminary
                  </Badge>
                )}
                
                {data.document_metadata.amendment_flag && (
                  <Badge variant="outline" className="bg-orange-100 text-orange-800">
                    <IconFlag className="w-3 h-3 mr-1" />
                    Amendment
                  </Badge>
                )}
                
                {data.document_metadata.audit_report_indicator && (
                  <Badge variant="outline" className="bg-green-100 text-green-800">
                    <IconCheck className="w-3 h-3 mr-1" />
                    Audited
                  </Badge>
                )}
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setShowMetadata(!showMetadata)}
              >
                {showMetadata ? 'Hide' : 'Show'} Metadata
              </Button>
              
              {onSourceDocumentView && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => onSourceDocumentView(data.document_id)}
                >
                  <IconFileText className="w-4 h-4 mr-1" />
                  View Source
                </Button>
              )}
              
              {onExport && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setShowExportDialog(true)}
                >
                  <IconDownload className="w-4 h-4 mr-1" />
                  Export
                </Button>
              )}
            </div>
          </div>
        </CardHeader>
        
        {/* Validation Status */}
        <CardContent className="pt-0">
          <ValidationStatusIndicator
            validationPassed={data.extraction_metadata.validation_passed}
            confidenceScore={data.extraction_metadata.overall_confidence_score}
            criticalIssues={data.extraction_metadata.critical_issues_count}
            errorIssues={data.extraction_metadata.error_issues_count}
            warningIssues={data.extraction_metadata.warning_issues_count}
            validationErrors={data.document_metadata.validation_errors}
            validationWarnings={data.document_metadata.validation_warnings}
          />
        </CardContent>
      </Card>

      {/* Metadata Section (Collapsible) */}
      {showMetadata && (
        <MetadataViewer metadata={data.document_metadata} />
      )}

      {/* Validation Issues Alert */}
      {hasValidationIssues() && (
        <Alert variant="destructive">
          <IconAlertTriangle className="h-4 w-4" />
          <AlertDescription>
            This document has validation issues that may affect data quality. 
            Review the validation status above for details.
          </AlertDescription>
        </Alert>
      )}

      {hasWarnings() && !hasValidationIssues() && (
        <Alert>
          <IconAlertTriangle className="h-4 w-4" />
          <AlertDescription>
            This document has validation warnings. Data quality is good but some items need attention.
          </AlertDescription>
        </Alert>
      )}

      {/* Financial Statements Tabs */}
      <Card>
        <CardHeader>
          <CardTitle>Financial Statements</CardTitle>
        </CardHeader>
        <CardContent>
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger 
                value="balance-sheet" 
                disabled={!data.balance_sheet}
                className="flex items-center space-x-2"
              >
                <span>Balance Sheet</span>
                {!data.balance_sheet && <Badge variant="outline" className="ml-1 text-xs">N/A</Badge>}
              </TabsTrigger>
              <TabsTrigger 
                value="income-statement" 
                disabled={!data.income_statement}
                className="flex items-center space-x-2"
              >
                <span>Income Statement</span>
                {!data.income_statement && <Badge variant="outline" className="ml-1 text-xs">N/A</Badge>}
              </TabsTrigger>
              <TabsTrigger 
                value="cash-flow" 
                disabled={!data.cash_flow_statement}
                className="flex items-center space-x-2"
              >
                <span>Cash Flow</span>
                {!data.cash_flow_statement && <Badge variant="outline" className="ml-1 text-xs">N/A</Badge>}
              </TabsTrigger>
            </TabsList>
            
            <div className="mt-6">
              <TabsContent value="balance-sheet" className="space-y-4">
                {data.balance_sheet ? (
                  <BalanceSheetViewer 
                    data={data.balance_sheet}
                    metadata={data.document_metadata}
                    onSourceReference={onSourceDocumentView}
                  />
                ) : (
                  <div className="text-center py-8 text-muted-foreground">
                    <IconFileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
                    <p>Balance Sheet data not available</p>
                  </div>
                )}
              </TabsContent>
              
              <TabsContent value="income-statement" className="space-y-4">
                {data.income_statement ? (
                  <IncomeStatementViewer 
                    data={data.income_statement}
                    metadata={data.document_metadata}
                    onSourceReference={onSourceDocumentView}
                  />
                ) : (
                  <div className="text-center py-8 text-muted-foreground">
                    <IconFileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
                    <p>Income Statement data not available</p>
                  </div>
                )}
              </TabsContent>
              
              <TabsContent value="cash-flow" className="space-y-4">
                {data.cash_flow_statement ? (
                  <CashFlowViewer 
                    data={data.cash_flow_statement}
                    metadata={data.document_metadata}
                    onSourceReference={onSourceDocumentView}
                  />
                ) : (
                  <div className="text-center py-8 text-muted-foreground">
                    <IconFileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
                    <p>Cash Flow Statement data not available</p>
                  </div>
                )}
              </TabsContent>
            </div>
          </Tabs>
        </CardContent>
      </Card>
      
      {/* Export Dialog */}
      <ExportDialogSimple
        isOpen={showExportDialog}
        onClose={() => setShowExportDialog(false)}
        documentIds={[data.document_id]}
        onExport={onExport || (async () => {})}
        availableFilters={{
          filingTypes: ['10-K', '10-Q', '6-K', 'annual_report', 'quarterly_report'],
          periodTypes: ['annual', 'quarterly', 'semi_annual'],
          currencies: ['USD', 'EUR', 'GBP', 'JPY', 'CAD'],
          languages: ['en', 'es', 'fr', 'de'],
          companies: [],
          tickers: [],
          dateRange: {}
        }}
      />
    </div>
  )
}

export default FinancialResultsViewer