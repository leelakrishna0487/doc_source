import React, { useState, useEffect } from 'react'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Input } from '@/components/ui/input'
import { Checkbox } from '@/components/ui/checkbox'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { 
  IconDownload, 
  IconFilter, 
  IconFileText,
  IconClock,
  IconLoader2
} from '@tabler/icons-react'
import { toast } from 'sonner'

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

const ExportDialog: React.FC<ExportDialogProps> = ({
  isOpen,
  onClose,
  documentIds = [],
  onExport,
  availableFilters
}) => {
  const [activeTab, setActiveTab] = useState('basic')
  const [isExporting, setIsExporting] = useState(false)
  
  // Basic export options
  const [exportOptions, setExportOptions] = useState<ExportOptions>({
    format: 'excel',
    includeMetadata: true,
    includeValidationDetails: true,
    aggregateMetadata: true
  })
  
  // Filter options
  const [exportFilter, setExportFilter] = useState<ExportFilter>({})
  const [useFilters, setUseFilters] = useState(false)
  
  // Scheduled export options
  const [scheduledOptions, setScheduledOptions] = useState<ScheduledExportOptions>({
    name: '',
    scheduleCron: '',
    notificationEmail: ''
  })
  const [isScheduled, setIsScheduled] = useState(false)
  
  // Reset form when dialog opens
  useEffect(() => {
    if (isOpen) {
      setActiveTab('basic')
      setIsExporting(false)
      setUseFilters(false)
      setIsScheduled(false)
      setExportFilter({})
      setScheduledOptions({
        name: '',
        scheduleCron: '',
        notificationEmail: ''
      })
    }
  }, [isOpen])
  
  const handleExport = async () => {
    try {
      setIsExporting(true)
      
      // Validate scheduled export if enabled
      if (isScheduled) {
        if (!scheduledOptions.name.trim()) {
          toast.error('Schedule name is required')
          return
        }
        if (!scheduledOptions.scheduleCron.trim()) {
          toast.error('Schedule cron expression is required')
          return
        }
      }
      
      await onExport(
        exportOptions,
        useFilters ? exportFilter : undefined,
        isScheduled ? scheduledOptions : undefined
      )
      
      toast.success(isScheduled ? 'Export scheduled successfully' : 'Export started successfully')
      onClose()
      
    } catch (error) {
      console.error('Export failed:', error)
      toast.error('Export failed. Please try again.')
    } finally {
      setIsExporting(false)
    }
  }
  
  const getExportSummary = () => {
    const parts = []
    
    if (documentIds.length > 0) {
      parts.push(`${documentIds.length} selected documents`)
    } else {
      parts.push('All documents')
    }
    
    if (useFilters) {
      const filterCount = Object.values(exportFilter).filter(v => 
        v !== undefined && v !== null && v !== '' && 
        (Array.isArray(v) ? v.length > 0 : true)
      ).length
      if (filterCount > 0) {
        parts.push(`${filterCount} filters applied`)
      }
    }
    
    parts.push(`${exportOptions.format.toUpperCase()} format`)
    
    if (isScheduled) {
      parts.push('scheduled export')
    }
    
    return parts.join(', ')
  }
  
  return (
    <Dialog open={isOpen} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center space-x-2">
            <IconDownload className="h-5 w-5" />
            <span>Export Financial Data</span>
          </DialogTitle>
          <DialogDescription>
            Export financial data with comprehensive metadata in multiple formats
          </DialogDescription>
        </DialogHeader>
        
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-4">
          <TabsList className="grid w-full grid-cols-4">
            <TabsTrigger value="basic">Basic Options</TabsTrigger>
            <TabsTrigger value="filters">Filters</TabsTrigger>
            <TabsTrigger value="schedule">Schedule</TabsTrigger>
            <TabsTrigger value="preview">Preview</TabsTrigger>
          </TabsList>
          
          <TabsContent value="basic" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Export Format</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-3 gap-4">
                  <div 
                    className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                      exportOptions.format === 'csv' 
                        ? 'border-primary bg-primary/5' 
                        : 'border-border hover:border-primary/50'
                    }`}
                    onClick={() => setExportOptions(prev => ({ ...prev, format: 'csv' }))}
                  >
                    <div className="flex items-center space-x-2">
                      <IconFileText className="h-5 w-5" />
                      <div>
                        <div className="font-medium">CSV</div>
                        <div className="text-sm text-muted-foreground">Comma-separated values</div>
                      </div>
                    </div>
                  </div>
                  
                  <div 
                    className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                      exportOptions.format === 'excel' 
                        ? 'border-primary bg-primary/5' 
                        : 'border-border hover:border-primary/50'
                    }`}
                    onClick={() => setExportOptions(prev => ({ ...prev, format: 'excel' }))}
                  >
                    <div className="flex items-center space-x-2">
                      <IconFileText className="h-5 w-5" />
                      <div>
                        <div className="font-medium">Excel</div>
                        <div className="text-sm text-muted-foreground">Multiple sheets</div>
                      </div>
                    </div>
                  </div>
                  
                  <div 
                    className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                      exportOptions.format === 'json' 
                        ? 'border-primary bg-primary/5' 
                        : 'border-border hover:border-primary/50'
                    }`}
                    onClick={() => setExportOptions(prev => ({ ...prev, format: 'json' }))}
                  >
                    <div className="flex items-center space-x-2">
                      <IconFileText className="h-5 w-5" />
                      <div>
                        <div className="font-medium">JSON</div>
                        <div className="text-sm text-muted-foreground">Structured data</div>
                      </div>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>
            
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Include Options</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="includeMetadata"
                    checked={exportOptions.includeMetadata}
                    onCheckedChange={(checked) => 
                      setExportOptions(prev => ({ ...prev, includeMetadata: !!checked }))
                    }
                  />
                  <Label htmlFor="includeMetadata" className="flex-1">
                    <div className="font-medium">Include Comprehensive Metadata</div>
                    <div className="text-sm text-muted-foreground">
                      Filing information, regulatory flags, and processing details
                    </div>
                  </Label>
                </div>
                
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="includeValidation"
                    checked={exportOptions.includeValidationDetails}
                    onCheckedChange={(checked) => 
                      setExportOptions(prev => ({ ...prev, includeValidationDetails: !!checked }))
                    }
                  />
                  <Label htmlFor="includeValidation" className="flex-1">
                    <div className="font-medium">Include Validation Details</div>
                    <div className="text-sm text-muted-foreground">
                      Validation errors, warnings, and quality scores
                    </div>
                  </Label>
                </div>
                
                <div className="flex items-center space-x-2">
                  <Checkbox
                    id="aggregateMetadata"
                    checked={exportOptions.aggregateMetadata}
                    onCheckedChange={(checked) => 
                      setExportOptions(prev => ({ ...prev, aggregateMetadata: !!checked }))
                    }
                  />
                  <Label htmlFor="aggregateMetadata" className="flex-1">
                    <div className="font-medium">Aggregate Metadata</div>
                    <div className="text-sm text-muted-foreground">
                      Include summary statistics across all documents
                    </div>
                  </Label>
                </div>
              </CardContent>
            </Card>
          </TabsContent>
          
          <TabsContent value="filters" className="space-y-4">
            <div className="flex items-center space-x-2 mb-4">
              <Checkbox
                id="useFilters"
                checked={useFilters}
                onCheckedChange={(checked) => setUseFilters(!!checked)}
              />
              <Label htmlFor="useFilters" className="font-medium">
                Apply metadata-based filters
              </Label>
            </div>
            
            {useFilters && (
              <div className="space-y-4">
                <Card>
                  <CardHeader>
                    <CardTitle className="text-lg flex items-center space-x-2">
                      <IconFilter className="h-5 w-5" />
                      <span>Document Filters</span>
                    </CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label>Filing Types</Label>
                        <Select
                          value={exportFilter.filingTypes?.[0] || ''}
                          onValueChange={(value) => 
                            setExportFilter(prev => ({ 
                              ...prev, 
                              filingTypes: value ? [value] : undefined 
                            }))
                          }
                        >
                          <SelectTrigger>
                            <SelectValue placeholder="All filing types" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="">All filing types</SelectItem>
                            {availableFilters?.filingTypes.map(type => (
                              <SelectItem key={type} value={type}>{type}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                      
                      <div className="space-y-2">
                        <Label>Period Types</Label>
                        <Select
                          value={exportFilter.periodTypes?.[0] || ''}
                          onValueChange={(value) => 
                            setExportFilter(prev => ({ 
                              ...prev, 
                              periodTypes: value ? [value] : undefined 
                            }))
                          }
                        >
                          <SelectTrigger>
                            <SelectValue placeholder="All period types" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="">All period types</SelectItem>
                            {availableFilters?.periodTypes.map(type => (
                              <SelectItem key={type} value={type}>{type}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                      
                      <div className="space-y-2">
                        <Label>Language</Label>
                        <Select
                          value={exportFilter.languages?.[0] || ''}
                          onValueChange={(value) => 
                            setExportFilter(prev => ({ 
                              ...prev, 
                              languages: value ? [value] : undefined 
                            }))
                          }
                        >
                          <SelectTrigger>
                            <SelectValue placeholder="All languages" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="">All languages</SelectItem>
                            {availableFilters?.languages.map(lang => (
                              <SelectItem key={lang} value={lang}>{lang}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                      
                      <div className="space-y-2">
                        <Label>Currency</Label>
                        <Select
                          value={exportFilter.currencies?.[0] || ''}
                          onValueChange={(value) => 
                            setExportFilter(prev => ({ 
                              ...prev, 
                              currencies: value ? [value] : undefined 
                            }))
                          }
                        >
                          <SelectTrigger>
                            <SelectValue placeholder="All currencies" />
                          </SelectTrigger>
                          <SelectContent>
                            <SelectItem value="">All currencies</SelectItem>
                            {availableFilters?.currencies.map(curr => (
                              <SelectItem key={curr} value={curr}>{curr}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    </div>
                    
                    <Separator />
                    
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label>Date Range Start</Label>
                        <Input
                          type="date"
                          value={exportFilter.dateRangeStart || ''}
                          onChange={(e) => 
                            setExportFilter(prev => ({ 
                              ...prev, 
                              dateRangeStart: e.target.value || undefined 
                            }))
                          }
                          min={availableFilters?.dateRange.minDate}
                          max={availableFilters?.dateRange.maxDate}
                        />
                      </div>
                      
                      <div className="space-y-2">
                        <Label>Date Range End</Label>
                        <Input
                          type="date"
                          value={exportFilter.dateRangeEnd || ''}
                          onChange={(e) => 
                            setExportFilter(prev => ({ 
                              ...prev, 
                              dateRangeEnd: e.target.value || undefined 
                            }))
                          }
                          min={availableFilters?.dateRange.minDate}
                          max={availableFilters?.dateRange.maxDate}
                        />
                      </div>
                    </div>
                    
                    <Separator />
                    
                    <div className="space-y-4">
                      <div className="flex items-center space-x-4">
                        <div className="flex items-center space-x-2">
                          <Checkbox
                            id="amendmentFilter"
                            checked={exportFilter.amendmentStatus === true}
                            onCheckedChange={(checked) => 
                              setExportFilter(prev => ({ 
                                ...prev, 
                                amendmentStatus: checked ? true : undefined 
                              }))
                            }
                          />
                          <Label htmlFor="amendmentFilter">Amendments only</Label>
                        </div>
                        
                        <div className="flex items-center space-x-2">
                          <Checkbox
                            id="preliminaryFilter"
                            checked={exportFilter.preliminaryStatus === true}
                            onCheckedChange={(checked) => 
                              setExportFilter(prev => ({ 
                                ...prev, 
                                preliminaryStatus: checked ? true : undefined 
                              }))
                            }
                          />
                          <Label htmlFor="preliminaryFilter">Preliminary only</Label>
                        </div>
                        
                        <div className="flex items-center space-x-2">
                          <Checkbox
                            id="auditFilter"
                            checked={exportFilter.auditStatus === true}
                            onCheckedChange={(checked) => 
                              setExportFilter(prev => ({ 
                                ...prev, 
                                auditStatus: checked ? true : undefined 
                              }))
                            }
                          />
                          <Label htmlFor="auditFilter">Audited only</Label>
                        </div>
                      </div>
                      
                      <div className="space-y-2">
                        <Label>Minimum Confidence Threshold</Label>
                        <Input
                          type="number"
                          min="0"
                          max="1"
                          step="0.1"
                          value={exportFilter.confidenceThreshold || ''}
                          onChange={(e) => 
                            setExportFilter(prev => ({ 
                              ...prev, 
                              confidenceThreshold: e.target.value ? parseFloat(e.target.value) : undefined 
                            }))
                          }
                          placeholder="0.0 - 1.0"
                        />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </div>
            )}
          </TabsContent>
          
          <TabsContent value="schedule" className="space-y-4">
            <div className="flex items-center space-x-2 mb-4">
              <Checkbox
                id="isScheduled"
                checked={isScheduled}
                onCheckedChange={(checked) => setIsScheduled(!!checked)}
              />
              <Label htmlFor="isScheduled" className="font-medium">
                Schedule this export to run automatically
              </Label>
            </div>
            
            {isScheduled && (
              <Card>
                <CardHeader>
                  <CardTitle className="text-lg flex items-center space-x-2">
                    <IconClock className="h-5 w-5" />
                    <span>Schedule Configuration</span>
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="scheduleName">Schedule Name *</Label>
                    <Input
                      id="scheduleName"
                      value={scheduledOptions.name}
                      onChange={(e) => 
                        setScheduledOptions(prev => ({ ...prev, name: e.target.value }))
                      }
                      placeholder="e.g., Monthly Financial Reports"
                    />
                  </div>
                  
                  <div className="space-y-2">
                    <Label htmlFor="scheduleCron">Schedule (Cron Expression) *</Label>
                    <Input
                      id="scheduleCron"
                      value={scheduledOptions.scheduleCron}
                      onChange={(e) => 
                        setScheduledOptions(prev => ({ ...prev, scheduleCron: e.target.value }))
                      }
                      placeholder="0 9 1 * * (1st of every month at 9 AM)"
                    />
                    <div className="text-sm text-muted-foreground">
                      Examples: "0 9 * * 1" (Every Monday at 9 AM), "0 0 1 * *" (1st of every month)
                    </div>
                  </div>
                  
                  <div className="space-y-2">
                    <Label htmlFor="notificationEmail">Notification Email</Label>
                    <Input
                      id="notificationEmail"
                      type="email"
                      value={scheduledOptions.notificationEmail}
                      onChange={(e) => 
                        setScheduledOptions(prev => ({ ...prev, notificationEmail: e.target.value }))
                      }
                      placeholder="your.email@company.com"
                    />
                  </div>
                </CardContent>
              </Card>
            )}
          </TabsContent>
          
          <TabsContent value="preview" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Export Summary</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-medium">Export Type:</span>
                    <Badge variant="outline">{getExportSummary()}</Badge>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="font-medium">Format:</span>
                    <Badge>{exportOptions.format.toUpperCase()}</Badge>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="font-medium">Include Metadata:</span>
                    <Badge variant={exportOptions.includeMetadata ? "default" : "secondary"}>
                      {exportOptions.includeMetadata ? "Yes" : "No"}
                    </Badge>
                  </div>
                  
                  <div className="flex items-center justify-between">
                    <span className="font-medium">Include Validation:</span>
                    <Badge variant={exportOptions.includeValidationDetails ? "default" : "secondary"}>
                      {exportOptions.includeValidationDetails ? "Yes" : "No"}
                    </Badge>
                  </div>
                  
                  {useFilters && (
                    <div className="flex items-center justify-between">
                      <span className="font-medium">Filters Applied:</span>
                      <Badge variant="outline">
                        {Object.values(exportFilter).filter(v => 
                          v !== undefined && v !== null && v !== '' && 
                          (Array.isArray(v) ? v.length > 0 : true)
                        ).length} filters
                      </Badge>
                    </div>
                  )}
                  
                  {isScheduled && (
                    <div className="space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="font-medium">Scheduled:</span>
                        <Badge variant="outline">Yes</Badge>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="font-medium">Schedule Name:</span>
                        <span className="text-sm">{scheduledOptions.name}</span>
                      </div>
                      <div className="flex items-center justify-between">
                        <span className="font-medium">Cron Expression:</span>
                        <code className="text-sm bg-muted px-2 py-1 rounded">
                          {scheduledOptions.scheduleCron}
                        </code>
                      </div>
                    </div>
                  )}
                </div>
                
                {(exportOptions.format === 'csv' && documentIds.length > 1) && (
                  <Alert>
                    <IconFileText className="h-4 w-4" />
                    <AlertDescription>
                      Multiple documents will be exported as a ZIP archive containing individual CSV files.
                    </AlertDescription>
                  </Alert>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
        
        <DialogFooter>
          <Button variant="outline" onClick={onClose} disabled={isExporting}>
            Cancel
          </Button>
          <Button onClick={handleExport} disabled={isExporting}>
            {isExporting ? (
              <>
                <IconLoader2 className="w-4 h-4 mr-2 animate-spin" />
                {isScheduled ? 'Scheduling...' : 'Exporting...'}
              </>
            ) : (
              <>
                {isScheduled ? (
                  <IconClock className="w-4 h-4 mr-2" />
                ) : (
                  <IconDownload className="w-4 h-4 mr-2" />
                )}
                {isScheduled ? 'Schedule Export' : 'Export Now'}
              </>
            )}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}

export default ExportDialog