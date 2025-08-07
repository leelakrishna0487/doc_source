import React, { useState, useMemo } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Separator } from '@/components/ui/separator'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { 
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { 
  IconTrendingUp, 
  IconTrendingDown, 
  IconMinus,
  IconArrowRight,
  IconCalendar,
  IconBuilding,
  IconAlertTriangle,
  IconCheck,
  IconX
} from '@tabler/icons-react'
import { FinancialResultsData } from './FinancialResultsViewer'

export interface ComparisonData {
  baseDocument: FinancialResultsData
  compareDocument: FinancialResultsData
}

interface FinancialComparisonProps {
  data: ComparisonData
  onExport?: () => void
  className?: string
}

interface ComparisonMetric {
  name: string
  baseValue: number | null
  compareValue: number | null
  change: number | null
  changePercent: number | null
  trend: 'up' | 'down' | 'flat'
  significance: 'high' | 'medium' | 'low'
}

const FinancialComparison: React.FC<FinancialComparisonProps> = ({
  data,
  onExport,
  className = ''
}) => {
  const [activeTab, setActiveTab] = useState('balance-sheet')
  const [comparisonView, setComparisonView] = useState<'side-by-side' | 'variance'>('side-by-side')
  const [significanceFilter, setSignificanceFilter] = useState<'all' | 'high' | 'medium'>('all')

  // Helper function to format currency values
  const formatCurrency = (value: number | null, currency = 'USD', scale = 'thousands'): string => {
    if (value === null || value === undefined) return 'N/A'
    
    const multiplier = scale === 'millions' ? 1000000 : scale === 'billions' ? 1000000000 : 1000
    const displayValue = value * multiplier
    
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: currency,
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(displayValue)
  }

  // Helper function to calculate change and trend
  const calculateChange = (baseValue: number | null, compareValue: number | null) => {
    if (baseValue === null || compareValue === null) return null
    
    const change = compareValue - baseValue
    const changePercent = baseValue !== 0 ? (change / Math.abs(baseValue)) * 100 : null
    
    let trend: 'up' | 'down' | 'flat' = 'flat'
    if (change > 0) trend = 'up'
    else if (change < 0) trend = 'down'
    
    let significance: 'high' | 'medium' | 'low' = 'low'
    if (changePercent !== null) {
      const absChangePercent = Math.abs(changePercent)
      if (absChangePercent >= 20) significance = 'high'
      else if (absChangePercent >= 5) significance = 'medium'
    }
    
    return { change, changePercent, trend, significance }
  }

  // Extract balance sheet comparison data
  const balanceSheetComparison = useMemo(() => {
    const baseBS = data.baseDocument.balance_sheet
    const compareBS = data.compareDocument.balance_sheet
    
    if (!baseBS || !compareBS) return []
    
    const metrics: ComparisonMetric[] = []
    
    // Helper to extract value from financial amount
    const getValue = (item: any) => {
      return item?.current_period?.value || null
    }
    
    // Assets
    const assetMetrics = [
      { key: 'cash_and_cash_equivalents', name: 'Cash and Cash Equivalents' },
      { key: 'accounts_receivable_net', name: 'Accounts Receivable, Net' },
      { key: 'inventory_total', name: 'Total Inventory' },
      { key: 'total_current_assets', name: 'Total Current Assets' },
      { key: 'property_plant_equipment_net', name: 'Property, Plant & Equipment, Net' },
      { key: 'goodwill', name: 'Goodwill' },
      { key: 'intangible_assets_net', name: 'Intangible Assets, Net' },
      { key: 'total_assets', name: 'Total Assets' },
    ]
    
    assetMetrics.forEach(metric => {
      const baseValue = getValue(baseBS[metric.key])
      const compareValue = getValue(compareBS[metric.key])
      const changeData = calculateChange(baseValue, compareValue)
      
      if (changeData) {
        metrics.push({
          name: metric.name,
          baseValue,
          compareValue,
          ...changeData
        })
      }
    })
    
    return metrics
  }, [data])

  // Extract income statement comparison data
  const incomeStatementComparison = useMemo(() => {
    const baseIS = data.baseDocument.income_statement
    const compareIS = data.compareDocument.income_statement
    
    if (!baseIS || !compareIS) return []
    
    const metrics: ComparisonMetric[] = []
    
    const getValue = (item: any) => {
      return item?.current_period?.value || null
    }
    
    const incomeMetrics = [
      { key: 'total_revenue', name: 'Total Revenue' },
      { key: 'cost_of_revenue', name: 'Cost of Revenue' },
      { key: 'gross_profit', name: 'Gross Profit' },
      { key: 'operating_expenses_total', name: 'Total Operating Expenses' },
      { key: 'operating_income', name: 'Operating Income' },
      { key: 'net_income', name: 'Net Income' },
      { key: 'earnings_per_share_basic', name: 'Basic EPS' },
      { key: 'earnings_per_share_diluted', name: 'Diluted EPS' },
    ]
    
    incomeMetrics.forEach(metric => {
      const baseValue = getValue(baseIS[metric.key])
      const compareValue = getValue(compareIS[metric.key])
      const changeData = calculateChange(baseValue, compareValue)
      
      if (changeData) {
        metrics.push({
          name: metric.name,
          baseValue,
          compareValue,
          ...changeData
        })
      }
    })
    
    return metrics
  }, [data])

  // Filter metrics by significance
  const filterMetricsBySignificance = (metrics: ComparisonMetric[]) => {
    if (significanceFilter === 'all') return metrics
    return metrics.filter(metric => metric.significance === significanceFilter)
  }

  // Render trend icon
  const renderTrendIcon = (trend: 'up' | 'down' | 'flat', significance: 'high' | 'medium' | 'low') => {
    const colorClass = significance === 'high' ? 'text-red-600' : 
                      significance === 'medium' ? 'text-yellow-600' : 'text-gray-500'
    
    switch (trend) {
      case 'up':
        return <IconTrendingUp className={`w-4 h-4 ${colorClass}`} />
      case 'down':
        return <IconTrendingDown className={`w-4 h-4 ${colorClass}`} />
      default:
        return <IconMinus className={`w-4 h-4 ${colorClass}`} />
    }
  }

  // Render significance badge
  const renderSignificanceBadge = (significance: 'high' | 'medium' | 'low') => {
    const variants = {
      high: 'destructive',
      medium: 'secondary',
      low: 'outline'
    } as const
    
    return <Badge variant={variants[significance]}>{significance.toUpperCase()}</Badge>
  }

  // Render comparison table
  const renderComparisonTable = (metrics: ComparisonMetric[], title: string) => {
    const filteredMetrics = filterMetricsBySignificance(metrics)
    
    if (filteredMetrics.length === 0) {
      return (
        <div className="text-center py-8 text-muted-foreground">
          <IconAlertTriangle className="h-12 w-12 mx-auto mb-4 opacity-50" />
          <p>No {title.toLowerCase()} data available for comparison</p>
        </div>
      )
    }

    return (
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">{title} Comparison</h3>
          <div className="flex items-center space-x-2">
            <Select value={significanceFilter} onValueChange={(value: any) => setSignificanceFilter(value)}>
              <SelectTrigger className="w-32">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Changes</SelectItem>
                <SelectItem value="high">High Impact</SelectItem>
                <SelectItem value="medium">Medium Impact</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Metric</TableHead>
              <TableHead className="text-right">
                {data.baseDocument.document_metadata.period_ended_on || 'Base Period'}
              </TableHead>
              <TableHead className="text-right">
                {data.compareDocument.document_metadata.period_ended_on || 'Compare Period'}
              </TableHead>
              <TableHead className="text-right">Change ($)</TableHead>
              <TableHead className="text-right">Change (%)</TableHead>
              <TableHead className="text-center">Trend</TableHead>
              <TableHead className="text-center">Impact</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filteredMetrics.map((metric, index) => (
              <TableRow key={index}>
                <TableCell className="font-medium">{metric.name}</TableCell>
                <TableCell className="text-right">
                  {formatCurrency(metric.baseValue)}
                </TableCell>
                <TableCell className="text-right">
                  {formatCurrency(metric.compareValue)}
                </TableCell>
                <TableCell className="text-right">
                  {metric.change !== null ? formatCurrency(metric.change) : 'N/A'}
                </TableCell>
                <TableCell className="text-right">
                  {metric.changePercent !== null ? `${metric.changePercent.toFixed(1)}%` : 'N/A'}
                </TableCell>
                <TableCell className="text-center">
                  {renderTrendIcon(metric.trend, metric.significance)}
                </TableCell>
                <TableCell className="text-center">
                  {renderSignificanceBadge(metric.significance)}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    )
  }

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Header */}
      <Card>
        <CardHeader>
          <div className="flex items-start justify-between">
            <div className="space-y-2">
              <CardTitle className="text-xl">Financial Statement Comparison</CardTitle>
              <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                <div className="flex items-center space-x-2">
                  <IconBuilding className="h-4 w-4" />
                  <span>{data.baseDocument.document_metadata.company_name}</span>
                </div>
                <IconArrowRight className="h-4 w-4" />
                <div className="flex items-center space-x-2">
                  <IconCalendar className="h-4 w-4" />
                  <span>
                    {data.baseDocument.document_metadata.period_ended_on} vs{' '}
                    {data.compareDocument.document_metadata.period_ended_on}
                  </span>
                </div>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <Select value={comparisonView} onValueChange={(value: any) => setComparisonView(value)}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="side-by-side">Side by Side</SelectItem>
                  <SelectItem value="variance">Variance Analysis</SelectItem>
                </SelectContent>
              </Select>
              
              {onExport && (
                <Button variant="outline" size="sm" onClick={onExport}>
                  Export Comparison
                </Button>
              )}
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Comparison Summary */}
      <Card>
        <CardHeader>
          <CardTitle>Comparison Summary</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">
                {balanceSheetComparison.filter(m => m.significance === 'high' && m.trend === 'up').length}
              </div>
              <div className="text-sm text-muted-foreground">High Impact Increases</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-red-600">
                {balanceSheetComparison.filter(m => m.significance === 'high' && m.trend === 'down').length}
              </div>
              <div className="text-sm text-muted-foreground">High Impact Decreases</div>
            </div>
            <div className="text-center">
              <div className="text-2xl font-bold text-gray-600">
                {balanceSheetComparison.filter(m => m.significance === 'medium').length}
              </div>
              <div className="text-sm text-muted-foreground">Medium Impact Changes</div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Comparison Tables */}
      <Card>
        <CardContent className="pt-6">
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="balance-sheet">Balance Sheet</TabsTrigger>
              <TabsTrigger value="income-statement">Income Statement</TabsTrigger>
              <TabsTrigger value="cash-flow">Cash Flow</TabsTrigger>
            </TabsList>
            
            <div className="mt-6">
              <TabsContent value="balance-sheet">
                {renderComparisonTable(balanceSheetComparison, 'Balance Sheet')}
              </TabsContent>
              
              <TabsContent value="income-statement">
                {renderComparisonTable(incomeStatementComparison, 'Income Statement')}
              </TabsContent>
              
              <TabsContent value="cash-flow">
                <div className="text-center py-8 text-muted-foreground">
                  <IconAlertTriangle className="h-12 w-12 mx-auto mb-4 opacity-50" />
                  <p>Cash flow comparison coming soon</p>
                </div>
              </TabsContent>
            </div>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  )
}

export default FinancialComparison