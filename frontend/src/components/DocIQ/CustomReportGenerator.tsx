import React, { useState, useMemo } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Checkbox } from '@/components/ui/checkbox'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Separator } from '@/components/ui/separator'
import { Badge } from '@/components/ui/badge'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { 
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog'
import { 
  IconFileText,
  IconDownload,
  IconSettings,
  IconTemplate,
  IconPlus,
  IconTrash,
  IconCopy,
  IconCheck,
  IconX,
  IconInfoCircle
} from '@tabler/icons-react'
import { FinancialResultsData } from './FinancialResultsViewer'

export interface ReportTemplate {
  id: string
  name: string
  description: string
  sections: ReportSection[]
  format: 'pdf' | 'excel' | 'word' | 'html'
  isDefault: boolean
  createdAt: string
  updatedAt: string
}

export interface ReportSection {
  id: string
  name: string
  type: 'summary' | 'financial_statements' | 'ratios' | 'trends' | 'comparison' | 'custom'
  enabled: boolean
  config: Record<string, any>
  order: number
}

interface CustomReportGeneratorProps {
  data: FinancialResultsData[]
  templates?: ReportTemplate[]
  onGenerateReport?: (template: ReportTemplate, data: FinancialResultsData[]) => Promise<void>
  onSaveTemplate?: (template: ReportTemplate) => Promise<void>
  onDeleteTemplate?: (templateId: string) => Promise<void>
  className?: string
}

const defaultTemplates: ReportTemplate[] = [
  {
    id: 'comprehensive',
    name: 'Comprehensive Financial Report',
    description: 'Complete financial analysis including all statements, ratios, and trends',
    format: 'pdf',
    isDefault: true,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    sections: [
      {
        id: 'exec-summary',
        name: 'Executive Summary',
        type: 'summary',
        enabled: true,
        order: 1,
        config: { includeKeyMetrics: true, includeHighlights: true }
      },
      {
        id: 'financial-statements',
        name: 'Financial Statements',
        type: 'financial_statements',
        enabled: true,
        order: 2,
        config: { includeBalanceSheet: true, includeIncomeStatement: true, includeCashFlow: true }
      },
      {
        id: 'ratio-analysis',
        name: 'Ratio Analysis',
        type: 'ratios',
        enabled: true,
        order: 3,
        config: { includeLiquidity: true, includeProfitability: true, includeLeverage: true, includeEfficiency: true }
      },
      {
        id: 'trend-analysis',
        name: 'Trend Analysis',
        type: 'trends',
        enabled: true,
        order: 4,
        config: { periods: 4, includeCharts: true }
      }
    ]
  },
  {
    id: 'executive-summary',
    name: 'Executive Summary Report',
    description: 'High-level overview with key metrics and highlights',
    format: 'pdf',
    isDefault: true,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    sections: [
      {
        id: 'exec-summary',
        name: 'Executive Summary',
        type: 'summary',
        enabled: true,
        order: 1,
        config: { includeKeyMetrics: true, includeHighlights: true, includeRecommendations: true }
      },
      {
        id: 'key-ratios',
        name: 'Key Financial Ratios',
        type: 'ratios',
        enabled: true,
        order: 2,
        config: { includeLiquidity: true, includeProfitability: true, topRatiosOnly: true }
      }
    ]
  },
  {
    id: 'ratio-analysis',
    name: 'Detailed Ratio Analysis',
    description: 'Comprehensive ratio analysis with industry benchmarks',
    format: 'excel',
    isDefault: true,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    sections: [
      {
        id: 'ratio-analysis',
        name: 'Complete Ratio Analysis',
        type: 'ratios',
        enabled: true,
        order: 1,
        config: { 
          includeLiquidity: true, 
          includeProfitability: true, 
          includeLeverage: true, 
          includeEfficiency: true,
          includeValuation: true,
          includeBenchmarks: true,
          includeFormulas: true
        }
      }
    ]
  }
]

const CustomReportGenerator: React.FC<CustomReportGeneratorProps> = ({
  data,
  templates = defaultTemplates,
  onGenerateReport,
  onSaveTemplate,
  onDeleteTemplate,
  className = ''
}) => {
  const [selectedTemplate, setSelectedTemplate] = useState<ReportTemplate | null>(templates[0] || null)
  const [isEditing, setIsEditing] = useState(false)
  const [editingTemplate, setEditingTemplate] = useState<ReportTemplate | null>(null)
  const [showTemplateDialog, setShowTemplateDialog] = useState(false)
  const [isGenerating, setIsGenerating] = useState(false)

  // Available section types
  const sectionTypes = [
    { 
      value: 'summary', 
      label: 'Executive Summary', 
      description: 'High-level overview and key insights' 
    },
    { 
      value: 'financial_statements', 
      label: 'Financial Statements', 
      description: 'Balance sheet, income statement, cash flow' 
    },
    { 
      value: 'ratios', 
      label: 'Ratio Analysis', 
      description: 'Financial ratios with benchmarks' 
    },
    { 
      value: 'trends', 
      label: 'Trend Analysis', 
      description: 'Multi-period trend charts and analysis' 
    },
    { 
      value: 'comparison', 
      label: 'Period Comparison', 
      description: 'Side-by-side period comparisons' 
    },
    { 
      value: 'custom', 
      label: 'Custom Section', 
      description: 'Custom content and analysis' 
    }
  ]

  // Handle template selection
  const handleTemplateSelect = (templateId: string) => {
    const template = templates.find(t => t.id === templateId)
    setSelectedTemplate(template || null)
  }

  // Handle template editing
  const handleEditTemplate = (template: ReportTemplate) => {
    setEditingTemplate({ ...template })
    setIsEditing(true)
    setShowTemplateDialog(true)
  }

  // Handle new template creation
  const handleNewTemplate = () => {
    const newTemplate: ReportTemplate = {
      id: `template-${Date.now()}`,
      name: 'New Report Template',
      description: 'Custom report template',
      format: 'pdf',
      isDefault: false,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      sections: []
    }
    setEditingTemplate(newTemplate)
    setIsEditing(false)
    setShowTemplateDialog(true)
  }

  // Handle template save
  const handleSaveTemplate = async () => {
    if (!editingTemplate || !onSaveTemplate) return
    
    try {
      await onSaveTemplate(editingTemplate)
      setShowTemplateDialog(false)
      setEditingTemplate(null)
    } catch (error) {
      console.error('Failed to save template:', error)
    }
  }

  // Handle section update
  const handleSectionUpdate = (sectionId: string, updates: Partial<ReportSection>) => {
    if (!editingTemplate) return
    
    setEditingTemplate({
      ...editingTemplate,
      sections: editingTemplate.sections.map(section =>
        section.id === sectionId ? { ...section, ...updates } : section
      )
    })
  }

  // Handle section addition
  const handleAddSection = () => {
    if (!editingTemplate) return
    
    const newSection: ReportSection = {
      id: `section-${Date.now()}`,
      name: 'New Section',
      type: 'summary',
      enabled: true,
      order: editingTemplate.sections.length + 1,
      config: {}
    }
    
    setEditingTemplate({
      ...editingTemplate,
      sections: [...editingTemplate.sections, newSection]
    })
  }

  // Handle section removal
  const handleRemoveSection = (sectionId: string) => {
    if (!editingTemplate) return
    
    setEditingTemplate({
      ...editingTemplate,
      sections: editingTemplate.sections.filter(section => section.id !== sectionId)
    })
  }

  // Handle report generation
  const handleGenerateReport = async () => {
    if (!selectedTemplate || !onGenerateReport) return
    
    setIsGenerating(true)
    try {
      await onGenerateReport(selectedTemplate, data)
    } catch (error) {
      console.error('Failed to generate report:', error)
    } finally {
      setIsGenerating(false)
    }
  }

  // Render section configuration
  const renderSectionConfig = (section: ReportSection) => {
    switch (section.type) {
      case 'summary':
        return (
          <div className="space-y-2">
            <div className="flex items-center space-x-2">
              <Checkbox
                id={`${section.id}-key-metrics`}
                checked={section.config.includeKeyMetrics || false}
                onCheckedChange={(checked) => 
                  handleSectionUpdate(section.id, { 
                    config: { ...section.config, includeKeyMetrics: checked } 
                  })
                }
              />
              <Label htmlFor={`${section.id}-key-metrics`}>Include Key Metrics</Label>
            </div>
            <div className="flex items-center space-x-2">
              <Checkbox
                id={`${section.id}-highlights`}
                checked={section.config.includeHighlights || false}
                onCheckedChange={(checked) => 
                  handleSectionUpdate(section.id, { 
                    config: { ...section.config, includeHighlights: checked } 
                  })
                }
              />
              <Label htmlFor={`${section.id}-highlights`}>Include Highlights</Label>
            </div>
          </div>
        )
      
      case 'financial_statements':
        return (
          <div className="space-y-2">
            <div className="flex items-center space-x-2">
              <Checkbox
                id={`${section.id}-balance-sheet`}
                checked={section.config.includeBalanceSheet || false}
                onCheckedChange={(checked) => 
                  handleSectionUpdate(section.id, { 
                    config: { ...section.config, includeBalanceSheet: checked } 
                  })
                }
              />
              <Label htmlFor={`${section.id}-balance-sheet`}>Balance Sheet</Label>
            </div>
            <div className="flex items-center space-x-2">
              <Checkbox
                id={`${section.id}-income-statement`}
                checked={section.config.includeIncomeStatement || false}
                onCheckedChange={(checked) => 
                  handleSectionUpdate(section.id, { 
                    config: { ...section.config, includeIncomeStatement: checked } 
                  })
                }
              />
              <Label htmlFor={`${section.id}-income-statement`}>Income Statement</Label>
            </div>
            <div className="flex items-center space-x-2">
              <Checkbox
                id={`${section.id}-cash-flow`}
                checked={section.config.includeCashFlow || false}
                onCheckedChange={(checked) => 
                  handleSectionUpdate(section.id, { 
                    config: { ...section.config, includeCashFlow: checked } 
                  })
                }
              />
              <Label htmlFor={`${section.id}-cash-flow`}>Cash Flow Statement</Label>
            </div>
          </div>
        )
      
      case 'ratios':
        return (
          <div className="space-y-2">
            <div className="flex items-center space-x-2">
              <Checkbox
                id={`${section.id}-liquidity`}
                checked={section.config.includeLiquidity || false}
                onCheckedChange={(checked) => 
                  handleSectionUpdate(section.id, { 
                    config: { ...section.config, includeLiquidity: checked } 
                  })
                }
              />
              <Label htmlFor={`${section.id}-liquidity`}>Liquidity Ratios</Label>
            </div>
            <div className="flex items-center space-x-2">
              <Checkbox
                id={`${section.id}-profitability`}
                checked={section.config.includeProfitability || false}
                onCheckedChange={(checked) => 
                  handleSectionUpdate(section.id, { 
                    config: { ...section.config, includeProfitability: checked } 
                  })
                }
              />
              <Label htmlFor={`${section.id}-profitability`}>Profitability Ratios</Label>
            </div>
            <div className="flex items-center space-x-2">
              <Checkbox
                id={`${section.id}-benchmarks`}
                checked={section.config.includeBenchmarks || false}
                onCheckedChange={(checked) => 
                  handleSectionUpdate(section.id, { 
                    config: { ...section.config, includeBenchmarks: checked } 
                  })
                }
              />
              <Label htmlFor={`${section.id}-benchmarks`}>Industry Benchmarks</Label>
            </div>
          </div>
        )
      
      default:
        return (
          <div className="text-sm text-muted-foreground">
            No configuration options available for this section type.
          </div>
        )
    }
  }

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Header */}
      <Card>
        <CardHeader>
          <div className="flex items-start justify-between">
            <div className="space-y-2">
              <CardTitle className="text-xl">Custom Report Generator</CardTitle>
              <div className="text-sm text-muted-foreground">
                Generate customized financial reports using configurable templates
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <Button variant="outline" size="sm" onClick={handleNewTemplate}>
                <IconPlus className="w-4 h-4 mr-1" />
                New Template
              </Button>
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Template Selection */}
      <Card>
        <CardHeader>
          <CardTitle>Select Report Template</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {templates.map(template => (
              <div
                key={template.id}
                className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                  selectedTemplate?.id === template.id 
                    ? 'border-blue-500 bg-blue-50' 
                    : 'border-gray-200 hover:border-gray-300'
                }`}
                onClick={() => handleTemplateSelect(template.id)}
              >
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center space-x-2">
                    <IconTemplate className="w-4 h-4" />
                    <span className="font-medium">{template.name}</span>
                  </div>
                  <div className="flex items-center space-x-1">
                    {template.isDefault && (
                      <Badge variant="outline" className="text-xs">Default</Badge>
                    )}
                    <Badge variant="secondary" className="text-xs">
                      {template.format.toUpperCase()}
                    </Badge>
                  </div>
                </div>
                <p className="text-sm text-muted-foreground mb-3">
                  {template.description}
                </p>
                <div className="flex items-center justify-between">
                  <span className="text-xs text-muted-foreground">
                    {template.sections.length} sections
                  </span>
                  <div className="flex items-center space-x-1">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={(e) => {
                        e.stopPropagation()
                        handleEditTemplate(template)
                      }}
                    >
                      <IconSettings className="w-3 h-3" />
                    </Button>
                    {!template.isDefault && onDeleteTemplate && (
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={(e) => {
                          e.stopPropagation()
                          onDeleteTemplate(template.id)
                        }}
                      >
                        <IconTrash className="w-3 h-3" />
                      </Button>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Selected Template Details */}
      {selectedTemplate && (
        <Card>
          <CardHeader>
            <div className="flex items-start justify-between">
              <div>
                <CardTitle>{selectedTemplate.name}</CardTitle>
                <div className="text-sm text-muted-foreground mt-1">
                  {selectedTemplate.description}
                </div>
              </div>
              <Badge variant="secondary">{selectedTemplate.format.toUpperCase()}</Badge>
            </div>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <h4 className="font-medium mb-2">Report Sections</h4>
              <div className="space-y-2">
                {selectedTemplate.sections
                  .sort((a, b) => a.order - b.order)
                  .map(section => (
                    <div key={section.id} className="flex items-center justify-between p-3 border rounded">
                      <div className="flex items-center space-x-3">
                        <div className={`w-2 h-2 rounded-full ${section.enabled ? 'bg-green-500' : 'bg-gray-300'}`} />
                        <div>
                          <div className="font-medium">{section.name}</div>
                          <div className="text-sm text-muted-foreground">
                            {sectionTypes.find(t => t.value === section.type)?.description}
                          </div>
                        </div>
                      </div>
                      <Badge variant="outline">{section.type}</Badge>
                    </div>
                  ))}
              </div>
            </div>
            
            <Separator />
            
            <div className="flex items-center justify-between">
              <div className="text-sm text-muted-foreground">
                Ready to generate report with {data.length} document(s)
              </div>
              <Button 
                onClick={handleGenerateReport}
                disabled={isGenerating || !onGenerateReport}
              >
                {isGenerating ? (
                  <>Generating...</>
                ) : (
                  <>
                    <IconDownload className="w-4 h-4 mr-1" />
                    Generate Report
                  </>
                )}
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Template Editor Dialog */}
      <Dialog open={showTemplateDialog} onOpenChange={setShowTemplateDialog}>
        <DialogContent className="max-w-4xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>
              {isEditing ? 'Edit Template' : 'Create New Template'}
            </DialogTitle>
            <DialogDescription>
              Configure your custom report template with sections and settings.
            </DialogDescription>
          </DialogHeader>
          
          {editingTemplate && (
            <div className="space-y-6">
              {/* Template Basic Info */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="template-name">Template Name</Label>
                  <Input
                    id="template-name"
                    value={editingTemplate.name}
                    onChange={(e) => setEditingTemplate({
                      ...editingTemplate,
                      name: e.target.value
                    })}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="template-format">Output Format</Label>
                  <Select
                    value={editingTemplate.format}
                    onValueChange={(value: any) => setEditingTemplate({
                      ...editingTemplate,
                      format: value
                    })}
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="pdf">PDF</SelectItem>
                      <SelectItem value="excel">Excel</SelectItem>
                      <SelectItem value="word">Word</SelectItem>
                      <SelectItem value="html">HTML</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
              
              <div className="space-y-2">
                <Label htmlFor="template-description">Description</Label>
                <Textarea
                  id="template-description"
                  value={editingTemplate.description}
                  onChange={(e) => setEditingTemplate({
                    ...editingTemplate,
                    description: e.target.value
                  })}
                  rows={2}
                />
              </div>

              <Separator />

              {/* Sections */}
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h4 className="font-medium">Report Sections</h4>
                  <Button variant="outline" size="sm" onClick={handleAddSection}>
                    <IconPlus className="w-4 h-4 mr-1" />
                    Add Section
                  </Button>
                </div>
                
                <div className="space-y-4">
                  {editingTemplate.sections
                    .sort((a, b) => a.order - b.order)
                    .map(section => (
                      <Card key={section.id}>
                        <CardContent className="pt-4">
                          <div className="space-y-4">
                            <div className="flex items-center justify-between">
                              <div className="flex items-center space-x-2">
                                <Checkbox
                                  checked={section.enabled}
                                  onCheckedChange={(checked) => 
                                    handleSectionUpdate(section.id, { enabled: !!checked })
                                  }
                                />
                                <Input
                                  value={section.name}
                                  onChange={(e) => 
                                    handleSectionUpdate(section.id, { name: e.target.value })
                                  }
                                  className="font-medium"
                                />
                              </div>
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => handleRemoveSection(section.id)}
                              >
                                <IconTrash className="w-4 h-4" />
                              </Button>
                            </div>
                            
                            <div className="grid grid-cols-2 gap-4">
                              <div className="space-y-2">
                                <Label>Section Type</Label>
                                <Select
                                  value={section.type}
                                  onValueChange={(value: any) => 
                                    handleSectionUpdate(section.id, { type: value })
                                  }
                                >
                                  <SelectTrigger>
                                    <SelectValue />
                                  </SelectTrigger>
                                  <SelectContent>
                                    {sectionTypes.map(type => (
                                      <SelectItem key={type.value} value={type.value}>
                                        {type.label}
                                      </SelectItem>
                                    ))}
                                  </SelectContent>
                                </Select>
                              </div>
                              <div className="space-y-2">
                                <Label>Order</Label>
                                <Input
                                  type="number"
                                  value={section.order}
                                  onChange={(e) => 
                                    handleSectionUpdate(section.id, { order: parseInt(e.target.value) || 1 })
                                  }
                                />
                              </div>
                            </div>
                            
                            <div className="space-y-2">
                              <Label>Section Configuration</Label>
                              {renderSectionConfig(section)}
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                </div>
              </div>
            </div>
          )}
          
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowTemplateDialog(false)}>
              Cancel
            </Button>
            <Button onClick={handleSaveTemplate}>
              Save Template
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}

export default CustomReportGenerator