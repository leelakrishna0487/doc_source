import React, { useState } from 'react'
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
import { IconUpload, IconFileText, IconChartBar } from '@tabler/icons-react'
import DocumentUpload from '@/components/DocIQ/DocumentUpload'
import DocumentManagement from '@/components/DocIQ/DocumentManagement'
import ProcessingStatusMonitor from '@/components/DocIQ/ProcessingStatusMonitor'
import { useDocumentUpload } from '@/hooks/useDocumentUpload'
import FinancialResultsViewer, { type FinancialResultsData } from '@/components/DocIQ/FinancialResultsViewer'
import type { DocumentFile } from '@/types/document'

const FinancialDocuments = () => {
  const { uploadedDocuments, isUploading, uploadProgress, uploadDocuments, removeDocument, refreshDocuments } = useDocumentUpload()
  const [selectedDocumentResults, setSelectedDocumentResults] = useState<FinancialResultsData | null>(null)
  const [showResults, setShowResults] = useState(false)

  const handleUploadComplete = (files: DocumentFile[]) => {
    uploadDocuments(files)
  }

  const handleRetryProcessing = (documentId: string) => {
    // In a real app, this would trigger reprocessing
    console.log('Retrying processing for document:', documentId)
  }

  const handleViewResults = (documentId: string) => {
    // In a real app, this would fetch the actual results from the API
    // For now, we'll create mock data to demonstrate the viewer
    const mockResults: FinancialResultsData = {
      document_id: documentId,
      extraction_id: `extraction_${documentId}`,
      document_metadata: {
        document_title: 'Apple Inc. - Form 10-K Annual Report',
        company_name: 'Apple Inc.',
        company_ticker: 'AAPL',
        filing_date: '2024-10-31',
        filing_type: '10-K',
        period_ended_on: '2024-09-30',
        period_type: 'annual',
        language: 'en',
        currency_presentation: 'USD',
        preliminary_flag: false,
        amendment_flag: false,
        audit_report_indicator: true,
        confidence_score: 0.95,
        quality_score: 0.92,
        validation_errors: [],
        validation_warnings: ['Minor formatting inconsistency in footnote 3']
      },
      balance_sheet: {
        cash_and_cash_equivalents: {
          name: 'Cash and Cash Equivalents',
          current_period: { value: 29943000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 28662000, currency: 'USD', scale: 'thousands' }
        },
        total_current_assets: {
          name: 'Total Current Assets',
          current_period: { value: 143566000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 135405000, currency: 'USD', scale: 'thousands' }
        },
        total_assets: {
          name: 'Total Assets',
          current_period: { value: 364840000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 352755000, currency: 'USD', scale: 'thousands' }
        },
        total_current_liabilities: {
          name: 'Total Current Liabilities',
          current_period: { value: 123930000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 133973000, currency: 'USD', scale: 'thousands' }
        },
        total_liabilities: {
          name: 'Total Liabilities',
          current_period: { value: 290020000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 290437000, currency: 'USD', scale: 'thousands' }
        },
        total_stockholders_equity: {
          name: 'Total Stockholders\' Equity',
          current_period: { value: 74820000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 62318000, currency: 'USD', scale: 'thousands' }
        },
        currency: 'USD',
        scale: 'thousands'
      },
      income_statement: {
        total_revenue: {
          name: 'Total Revenue',
          current_period: { value: 391035000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 383285000, currency: 'USD', scale: 'thousands' }
        },
        cost_of_revenue: {
          name: 'Cost of Revenue',
          current_period: { value: 210352000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 214137000, currency: 'USD', scale: 'thousands' }
        },
        gross_profit: {
          name: 'Gross Profit',
          current_period: { value: 180683000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 169148000, currency: 'USD', scale: 'thousands' }
        },
        operating_income: {
          name: 'Operating Income',
          current_period: { value: 123180000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 119437000, currency: 'USD', scale: 'thousands' }
        },
        net_income: {
          name: 'Net Income',
          current_period: { value: 97394000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 99803000, currency: 'USD', scale: 'thousands' }
        },
        currency: 'USD',
        scale: 'thousands'
      },
      cash_flow_statement: {
        net_income: {
          name: 'Net Income',
          current_period: { value: 97394000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 99803000, currency: 'USD', scale: 'thousands' }
        },
        net_cash_from_operating_activities: {
          name: 'Net Cash from Operating Activities',
          current_period: { value: 118327000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 122151000, currency: 'USD', scale: 'thousands' }
        },
        net_cash_from_investing_activities: {
          name: 'Net Cash from Investing Activities',
          current_period: { value: -9447000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: -22354000, currency: 'USD', scale: 'thousands' }
        },
        net_cash_from_financing_activities: {
          name: 'Net Cash from Financing Activities',
          current_period: { value: -108488000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: -110749000, currency: 'USD', scale: 'thousands' }
        },
        cash_end_of_period: {
          name: 'Cash and Cash Equivalents, End of Period',
          current_period: { value: 29943000, currency: 'USD', scale: 'thousands' },
          prior_period: { value: 28662000, currency: 'USD', scale: 'thousands' }
        },
        currency: 'USD',
        scale: 'thousands'
      },
      extraction_metadata: {
        overall_confidence_score: 0.95,
        validation_passed: true,
        critical_issues_count: 0,
        error_issues_count: 0,
        warning_issues_count: 1,
        extraction_duration_seconds: 45.2,
        model_used: 'gpt-4'
      },
      status: 'completed',
      created_at: new Date().toISOString()
    }
    
    setSelectedDocumentResults(mockResults)
    setShowResults(true)
  }

  const handleExportResults = async (options: any, filter?: any, scheduled?: unknown) => {
    // In a real app, this would trigger the export functionality
    console.log(`Exporting results in ${options.format} format`, { options, filter, scheduled })
  }

  const handleSourceDocumentView = (documentId: string) => {
    // In a real app, this would open the source document viewer
    console.log(`Viewing source document: ${documentId}`)
  }

  const handleBackToDocuments = () => {
    setShowResults(false)
    setSelectedDocumentResults(null)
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
                  <BreadcrumbLink href="/dashboard">
                    Document Sourcing
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem className="hidden md:block">
                  <BreadcrumbLink href="/dociq/financial">
                    DocIQ™
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator className="hidden md:block" />
                <BreadcrumbItem>
                  <BreadcrumbPage>Financial</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          </div>
        </header>
        <div className="flex flex-1 flex-col gap-4 p-4 pt-0">
          <div className="@container/main min-h-[100vh] flex-1 rounded-xl bg-muted/50 md:min-h-min">
            <div className="flex-1 space-y-4 p-4 md:p-8 pt-6">
              {/* Header */}
              <div className="flex items-center justify-between">
                <div>
                  <h1 className="text-3xl font-bold">DocIQ™ Financial</h1>
                  <p className="text-muted-foreground">
                    Advanced financial document intelligence and extraction
                  </p>
                </div>
                <Button>
                  <IconUpload className="mr-2 h-4 w-4" />
                  Upload Document
                </Button>
              </div>

              {/* Quick Stats */}
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Documents Processed</CardTitle>
              <IconFileText className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{uploadedDocuments.length}</div>
              <p className="text-xs text-muted-foreground">
                {uploadedDocuments.length === 0 ? 'No documents yet' : `${uploadedDocuments.length} document${uploadedDocuments.length > 1 ? 's' : ''} processed`}
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Extraction Success Rate</CardTitle>
              <IconChartBar className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {uploadedDocuments.length > 0 
                  ? `${Math.round((uploadedDocuments.filter(d => d.status === 'completed').length / uploadedDocuments.length) * 100)}%`
                  : '--'
                }
              </div>
              <p className="text-xs text-muted-foreground">
                {uploadedDocuments.length > 0 ? 'Based on processed documents' : 'No data available'}
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Jobs</CardTitle>
              <Badge variant="secondary">
                {uploadedDocuments.filter(d => d.status === 'processing').length}
              </Badge>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {uploadedDocuments.filter(d => d.status === 'processing').length}
              </div>
              <p className="text-xs text-muted-foreground">
                {isUploading ? 'Processing documents...' : 'No active processing'}
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Data Quality</CardTitle>
              <Badge variant="outline">
                {uploadedDocuments.length > 0 ? 'Good' : 'N/A'}
              </Badge>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {uploadedDocuments.length > 0 ? '95%' : '--'}
              </div>
              <p className="text-xs text-muted-foreground">
                {uploadedDocuments.length > 0 ? 'Average data quality score' : 'No quality metrics'}
              </p>
            </CardContent>
          </Card>
              </div>

              {/* Main Content Area */}
              <div className="space-y-6">
          {showResults && selectedDocumentResults ? (
            /* Financial Results Viewer */
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <Button
                  variant="outline"
                  onClick={handleBackToDocuments}
                >
                  ← Back to Documents
                </Button>
              </div>
              
              <FinancialResultsViewer
                data={selectedDocumentResults}
                onExport={handleExportResults}
                onSourceDocumentView={handleSourceDocumentView}
              />
            </div>
          ) : (
            <>
              {/* Document Upload Section */}
              <DocumentUpload 
                onUploadComplete={handleUploadComplete}
              />

              {/* Processing Status Monitor */}
              {(uploadedDocuments.some(doc => doc.status === 'processing') || uploadProgress.length > 0) && (
                <ProcessingStatusMonitor
                  documents={uploadedDocuments}
                  uploadProgress={uploadProgress}
                  onRetryProcessing={handleRetryProcessing}
                />
              )}

              {/* Document Management Dashboard */}
              <DocumentManagement
                documents={uploadedDocuments}
                onRemoveDocument={removeDocument}
                onRefreshDocuments={refreshDocuments}
                onViewResults={handleViewResults}
              />
            </>
          )}
              </div>

              {/* Getting Started Guide */}
              <Card>
          <CardHeader>
            <CardTitle>Getting Started with DocIQ™ Financial</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-4 md:grid-cols-3">
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <Badge variant="outline">1</Badge>
                  <h4 className="font-medium">Upload Documents</h4>
                </div>
                <p className="text-sm text-muted-foreground">
                  Upload your financial documents (10-K, 10-Q, annual reports, etc.)
                </p>
              </div>
              
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <Badge variant="outline">2</Badge>
                  <h4 className="font-medium">Extract Data</h4>
                </div>
                <p className="text-sm text-muted-foreground">
                  AI extracts structured financial data using validated schemas
                </p>
              </div>
              
              <div className="space-y-2">
                <div className="flex items-center space-x-2">
                  <Badge variant="outline">3</Badge>
                  <h4 className="font-medium">Analyze & Export</h4>
                </div>
                <p className="text-sm text-muted-foreground">
                  View results, compare documents, and export structured data
                </p>
              </div>
            </div>
          </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </SidebarInset>
    </SidebarProvider>
  )
}

export default FinancialDocuments