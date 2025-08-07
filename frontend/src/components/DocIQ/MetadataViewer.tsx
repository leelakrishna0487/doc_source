import React from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { 
  IconBuilding, 
  IconCalendar, 
  IconCurrency, 
  IconFlag, 
  IconFileText,
  IconGlobe,
  IconShield,
  IconTrendingUp,
  IconClock,
  IconUser
} from '@tabler/icons-react'

interface DocumentMetadata {
  document_title?: string
  company_name?: string
  company_ticker?: string
  company_cik?: string
  filing_date?: string
  filing_type?: string
  filing_source?: string
  period_ended_on?: string
  period_start_date?: string
  period_type?: string
  fiscal_year?: number
  fiscal_quarter?: number
  language: string
  currency_presentation?: string
  preliminary_flag: boolean
  amendment_flag: boolean
  errata_amendment_flag: boolean
  restatement_flag: boolean
  going_concern_flag: boolean
  material_weakness_flag: boolean
  amendment_number?: number
  original_filing_date?: string
  audit_report_indicator: boolean
  audit_firm_name?: string
  audit_opinion?: string
  audit_report_date?: string
  notes_extraction_available: boolean
  notes_count?: number
  sarbanes_oxley_certification: boolean
  management_discussion_analysis: boolean
  confidence_score?: number
  quality_score?: number
  extraction_timestamp?: string
  extraction_method?: string
  extraction_version?: string
  human_reviewed: boolean
  reviewer_name?: string
  review_date?: string
  page_count?: number
  table_count?: number
  validation_errors: string[]
  validation_warnings: string[]
}

interface MetadataViewerProps {
  metadata: DocumentMetadata
}

const MetadataViewer: React.FC<MetadataViewerProps> = ({ metadata }) => {
  const formatDate = (dateString?: string) => {
    if (!dateString) return 'N/A'
    return new Date(dateString).toLocaleDateString()
  }

  const formatDateTime = (dateString?: string) => {
    if (!dateString) return 'N/A'
    return new Date(dateString).toLocaleString()
  }

  const getBooleanBadge = (value: boolean, trueLabel: string, falseLabel?: string) => {
    if (value) {
      return <Badge variant="default" className="bg-green-100 text-green-800">{trueLabel}</Badge>
    } else if (falseLabel) {
      return <Badge variant="outline">{falseLabel}</Badge>
    }
    return null
  }

  const getAuditOpinionBadge = (opinion?: string) => {
    if (!opinion) return null
    
    const colors = {
      'unqualified': 'bg-green-100 text-green-800',
      'qualified': 'bg-yellow-100 text-yellow-800',
      'adverse': 'bg-red-100 text-red-800',
      'disclaimer': 'bg-orange-100 text-orange-800'
    }
    
    return (
      <Badge variant="outline" className={colors[opinion as keyof typeof colors] || ''}>
        {opinion.charAt(0).toUpperCase() + opinion.slice(1)}
      </Badge>
    )
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <IconFileText className="h-5 w-5" />
          <span>Document Metadata</span>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Company Information */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconBuilding className="h-4 w-4" />
            <span>Company Information</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Company Name:</span>
              <p className="font-medium">{metadata.company_name || 'N/A'}</p>
            </div>
            <div>
              <span className="text-muted-foreground">Ticker Symbol:</span>
              <p className="font-medium">
                {metadata.company_ticker ? (
                  <Badge variant="outline">{metadata.company_ticker}</Badge>
                ) : 'N/A'}
              </p>
            </div>
            <div>
              <span className="text-muted-foreground">CIK:</span>
              <p className="font-medium">{metadata.company_cik || 'N/A'}</p>
            </div>
          </div>
        </div>

        <Separator />

        {/* Filing Information */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconCalendar className="h-4 w-4" />
            <span>Filing Information</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Filing Date:</span>
              <p className="font-medium">{formatDate(metadata.filing_date)}</p>
            </div>
            <div>
              <span className="text-muted-foreground">Filing Type:</span>
              <p className="font-medium">
                {metadata.filing_type ? (
                  <Badge variant="outline">{metadata.filing_type}</Badge>
                ) : 'N/A'}
              </p>
            </div>
            <div>
              <span className="text-muted-foreground">Filing Source:</span>
              <p className="font-medium">{metadata.filing_source || 'N/A'}</p>
            </div>
          </div>
        </div>

        <Separator />

        {/* Period Information */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconClock className="h-4 w-4" />
            <span>Period Information</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Period Ended:</span>
              <p className="font-medium">{formatDate(metadata.period_ended_on)}</p>
            </div>
            <div>
              <span className="text-muted-foreground">Period Start:</span>
              <p className="font-medium">{formatDate(metadata.period_start_date)}</p>
            </div>
            <div>
              <span className="text-muted-foreground">Period Type:</span>
              <p className="font-medium">
                {metadata.period_type ? (
                  <Badge variant="outline">{metadata.period_type}</Badge>
                ) : 'N/A'}
              </p>
            </div>
            <div>
              <span className="text-muted-foreground">Fiscal Year:</span>
              <p className="font-medium">{metadata.fiscal_year || 'N/A'}</p>
            </div>
            {metadata.fiscal_quarter && (
              <div>
                <span className="text-muted-foreground">Fiscal Quarter:</span>
                <p className="font-medium">Q{metadata.fiscal_quarter}</p>
              </div>
            )}
          </div>
        </div>

        <Separator />

        {/* Document Properties */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconGlobe className="h-4 w-4" />
            <span>Document Properties</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Language:</span>
              <p className="font-medium">
                <Badge variant="outline">{metadata.language.toUpperCase()}</Badge>
              </p>
            </div>
            <div>
              <span className="text-muted-foreground">Currency:</span>
              <p className="font-medium">
                {metadata.currency_presentation ? (
                  <Badge variant="outline" className="flex items-center space-x-1">
                    <IconCurrency className="w-3 h-3" />
                    <span>{metadata.currency_presentation}</span>
                  </Badge>
                ) : 'N/A'}
              </p>
            </div>
            <div>
              <span className="text-muted-foreground">Page Count:</span>
              <p className="font-medium">{metadata.page_count || 'N/A'}</p>
            </div>
            <div>
              <span className="text-muted-foreground">Table Count:</span>
              <p className="font-medium">{metadata.table_count || 'N/A'}</p>
            </div>
          </div>
        </div>

        <Separator />

        {/* Regulatory Flags */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconFlag className="h-4 w-4" />
            <span>Regulatory Flags</span>
          </h4>
          <div className="flex flex-wrap gap-2">
            {getBooleanBadge(metadata.preliminary_flag, 'Preliminary')}
            {getBooleanBadge(metadata.amendment_flag, 'Amendment')}
            {getBooleanBadge(metadata.errata_amendment_flag, 'Errata Amendment')}
            {getBooleanBadge(metadata.restatement_flag, 'Restatement')}
            {getBooleanBadge(metadata.going_concern_flag, 'Going Concern')}
            {getBooleanBadge(metadata.material_weakness_flag, 'Material Weakness')}
            {getBooleanBadge(metadata.sarbanes_oxley_certification, 'SOX Certified')}
            {getBooleanBadge(metadata.management_discussion_analysis, 'MD&A Present')}
            
            {metadata.amendment_number && (
              <Badge variant="outline">Amendment #{metadata.amendment_number}</Badge>
            )}
            
            {!metadata.preliminary_flag && !metadata.amendment_flag && !metadata.errata_amendment_flag && 
             !metadata.restatement_flag && !metadata.going_concern_flag && !metadata.material_weakness_flag && (
              <Badge variant="outline" className="bg-green-100 text-green-800">No Regulatory Flags</Badge>
            )}
          </div>
          
          {metadata.original_filing_date && (
            <div className="text-sm">
              <span className="text-muted-foreground">Original Filing Date:</span>
              <span className="ml-2 font-medium">{formatDate(metadata.original_filing_date)}</span>
            </div>
          )}
        </div>

        <Separator />

        {/* Audit Information */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconShield className="h-4 w-4" />
            <span>Audit Information</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Audit Report:</span>
              <p className="font-medium">
                {getBooleanBadge(metadata.audit_report_indicator, 'Present', 'Not Present')}
              </p>
            </div>
            {metadata.audit_firm_name && (
              <div>
                <span className="text-muted-foreground">Audit Firm:</span>
                <p className="font-medium">{metadata.audit_firm_name}</p>
              </div>
            )}
            {metadata.audit_opinion && (
              <div>
                <span className="text-muted-foreground">Audit Opinion:</span>
                <p className="font-medium">{getAuditOpinionBadge(metadata.audit_opinion)}</p>
              </div>
            )}
            {metadata.audit_report_date && (
              <div>
                <span className="text-muted-foreground">Audit Report Date:</span>
                <p className="font-medium">{formatDate(metadata.audit_report_date)}</p>
              </div>
            )}
          </div>
        </div>

        <Separator />

        {/* Notes Information */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconFileText className="h-4 w-4" />
            <span>Notes Information</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Notes Extracted:</span>
              <p className="font-medium">
                {getBooleanBadge(metadata.notes_extraction_available, 'Yes', 'No')}
              </p>
            </div>
            {metadata.notes_count && (
              <div>
                <span className="text-muted-foreground">Notes Count:</span>
                <p className="font-medium">{metadata.notes_count}</p>
              </div>
            )}
          </div>
        </div>

        <Separator />

        {/* Quality Metrics */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconTrendingUp className="h-4 w-4" />
            <span>Quality Metrics</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-sm">
            {metadata.confidence_score !== undefined && (
              <div>
                <span className="text-muted-foreground">Confidence Score:</span>
                <p className="font-medium">
                  <Badge variant="outline" className="bg-blue-100 text-blue-800">
                    {Math.round(metadata.confidence_score * 100)}%
                  </Badge>
                </p>
              </div>
            )}
            {metadata.quality_score !== undefined && (
              <div>
                <span className="text-muted-foreground">Quality Score:</span>
                <p className="font-medium">
                  <Badge variant="outline" className="bg-green-100 text-green-800">
                    {Math.round(metadata.quality_score * 100)}%
                  </Badge>
                </p>
              </div>
            )}
            <div>
              <span className="text-muted-foreground">Human Reviewed:</span>
              <p className="font-medium">
                {getBooleanBadge(metadata.human_reviewed, 'Yes', 'No')}
              </p>
            </div>
          </div>
          
          {metadata.reviewer_name && (
            <div className="text-sm">
              <span className="text-muted-foreground">Reviewer:</span>
              <span className="ml-2 font-medium">{metadata.reviewer_name}</span>
              {metadata.review_date && (
                <span className="ml-2 text-muted-foreground">
                  on {formatDateTime(metadata.review_date)}
                </span>
              )}
            </div>
          )}
        </div>

        <Separator />

        {/* Processing Information */}
        <div className="space-y-3">
          <h4 className="font-medium flex items-center space-x-2">
            <IconUser className="h-4 w-4" />
            <span>Processing Information</span>
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Extraction Method:</span>
              <p className="font-medium">{metadata.extraction_method || 'N/A'}</p>
            </div>
            <div>
              <span className="text-muted-foreground">Extraction Version:</span>
              <p className="font-medium">{metadata.extraction_version || 'N/A'}</p>
            </div>
            <div>
              <span className="text-muted-foreground">Extraction Time:</span>
              <p className="font-medium">{formatDateTime(metadata.extraction_timestamp)}</p>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  )
}

export default MetadataViewer