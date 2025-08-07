import React, { useState, useMemo } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Checkbox } from '@/components/ui/checkbox'
import { 
  LineChart, 
  Line, 
  BarChart, 
  Bar, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  Legend, 
  ResponsiveContainer,
  Area,
  AreaChart
} from 'recharts'
import { 
  IconTrendingUp, 
  IconTrendingDown, 
  IconMinus,
  IconChartLine,
  IconChartBar,
  IconChartArea,
  IconCalendar,
  IconDownload
} from '@tabler/icons-react'
import { FinancialResultsData } from './FinancialResultsViewer'

export interface TrendAnalysisData {
  documents: FinancialResultsData[]
  timeframe: 'quarterly' | 'annual' | 'mixed'
}

interface TrendAnalysisProps {
  data: TrendAnalysisData
  onExport?: () => void
  className?: string
}

interface TrendDataPoint {
  period: string
  date: string
  [key: string]: string | number
}

interface TrendMetric {
  key: string
  name: string
  color: string
  visible: boolean
}

const TrendAnalysis: React.FC<TrendAnalysisProps> = ({
  data,
  onExport,
  className = ''
}) => {
  const [activeTab, setActiveTab] = useState('revenue-profitability')
  const [chartType, setChartType] = useState<'line' | 'bar' | 'area'>('line')
  const [selectedMetrics, setSelectedMetrics] = useState<string[]>([
    'total_revenue',
    'gross_profit',
    'operating_income',
    'net_income'
  ])

  // Define available metrics for different categories
  const metricCategories = {
    'revenue-profitability': [
      { key: 'total_revenue', name: 'Total Revenue', color: '#3b82f6' },
      { key: 'gross_profit', name: 'Gross Profit', color: '#10b981' },
      { key: 'operating_income', name: 'Operating Income', color: '#f59e0b' },
      { key: 'net_income', name: 'Net Income', color: '#ef4444' },
      { key: 'earnings_per_share_diluted', name: 'Diluted EPS', color: '#8b5cf6' }
    ],
    'assets-liabilities': [
      { key: 'total_assets', name: 'Total Assets', color: '#3b82f6' },
      { key: 'total_current_assets', name: 'Current Assets', color: '#06b6d4' },
      { key: 'total_liabilities', name: 'Total Liabilities', color: '#ef4444' },
      { key: 'total_current_liabilities', name: 'Current Liabilities', color: '#f97316' },
      { key: 'total_stockholders_equity', name: 'Stockholders Equity', color: '#10b981' }
    ],
    'liquidity-efficiency': [
      { key: 'cash_and_cash_equivalents', name: 'Cash & Cash Equivalents', color: '#3b82f6' },
      { key: 'accounts_receivable_net', name: 'Accounts Receivable', color: '#10b981' },
      { key: 'inventory_total', name: 'Total Inventory', color: '#f59e0b' },
      { key: 'accounts_payable', name: 'Accounts Payable', color: '#ef4444' }
    ]
  }

  // Process data for trend visualization
  const trendData = useMemo(() => {
    const sortedDocs = [...data.documents].sort((a, b) => {
      const dateA = new Date(a.document_metadata.period_ended_on || a.created_at)
      const dateB = new Date(b.document_metadata.period_ended_on || b.created_at)
      return dateA.getTime() - dateB.getTime()
    })

    return sortedDocs.map(doc => {
      const dataPoint: TrendDataPoint = {
        period: doc.document_metadata.period_ended_on || 'Unknown',
        date: doc.document_metadata.period_ended_on || doc.created_at
      }

      // Extract values from different financial statements
      const extractValue = (statement: any, key: string): number | null => {
        if (!statement || !statement[key]) return null
        const item = statement[key]
        return item?.current_period?.value || null
      }

      // Revenue and profitability metrics from income statement
      if (doc.income_statement) {
        dataPoint.total_revenue = extractValue(doc.income_statement, 'total_revenue') || 0
        dataPoint.gross_profit = extractValue(doc.income_statement, 'gross_profit') || 0
        dataPoint.operating_income = extractValue(doc.income_statement, 'operating_income') || 0
        dataPoint.net_income = extractValue(doc.income_statement, 'net_income') || 0
        dataPoint.earnings_per_share_diluted = extractValue(doc.income_statement, 'earnings_per_share_diluted') || 0
      }

      // Balance sheet metrics
      if (doc.balance_sheet) {
        dataPoint.total_assets = extractValue(doc.balance_sheet, 'total_assets') || 0
        dataPoint.total_current_assets = extractValue(doc.balance_sheet, 'total_current_assets') || 0
        dataPoint.total_liabilities = extractValue(doc.balance_sheet, 'total_liabilities') || 0
        dataPoint.total_current_liabilities = extractValue(doc.balance_sheet, 'total_current_liabilities') || 0
        dataPoint.total_stockholders_equity = extractValue(doc.balance_sheet, 'total_stockholders_equity') || 0
        dataPoint.cash_and_cash_equivalents = extractValue(doc.balance_sheet, 'cash_and_cash_equivalents') || 0
        dataPoint.accounts_receivable_net = extractValue(doc.balance_sheet, 'accounts_receivable_net') || 0
        dataPoint.inventory_total = extractValue(doc.balance_sheet, 'inventory_total') || 0
        dataPoint.accounts_payable = extractValue(doc.balance_sheet, 'accounts_payable') || 0
      }

      return dataPoint
    })
  }, [data.documents])

  // Calculate trend statistics
  const trendStats = useMemo(() => {
    const stats: Record<string, any> = {}
    
    metricCategories[activeTab as keyof typeof metricCategories]?.forEach(metric => {
      const values = trendData
        .map(d => d[metric.key] as number)
        .filter(v => v !== null && v !== undefined && !isNaN(v))
      
      if (values.length >= 2) {
        const firstValue = values[0]
        const lastValue = values[values.length - 1]
        const change = lastValue - firstValue
        const changePercent = firstValue !== 0 ? (change / Math.abs(firstValue)) * 100 : 0
        
        // Calculate compound annual growth rate (CAGR) if we have multiple periods
        let cagr = 0
        if (values.length > 1 && firstValue > 0) {
          const periods = values.length - 1
          cagr = (Math.pow(lastValue / firstValue, 1 / periods) - 1) * 100
        }
        
        // Determine trend direction
        let trend: 'up' | 'down' | 'flat' = 'flat'
        if (changePercent > 5) trend = 'up'
        else if (changePercent < -5) trend = 'down'
        
        stats[metric.key] = {
          name: metric.name,
          firstValue,
          lastValue,
          change,
          changePercent,
          cagr,
          trend,
          dataPoints: values.length
        }
      }
    })
    
    return stats
  }, [trendData, activeTab])

  // Format currency for display
  const formatCurrency = (value: number): string => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
      notation: 'compact',
      compactDisplay: 'short'
    }).format(value * 1000) // Assuming values are in thousands
  }

  // Format percentage
  const formatPercent = (value: number): string => {
    return `${value >= 0 ? '+' : ''}${value.toFixed(1)}%`
  }

  // Custom tooltip for charts
  const CustomTooltip = ({ active, payload, label }: any) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 border rounded-lg shadow-lg">
          <p className="font-medium">{`Period: ${label}`}</p>
          {payload.map((entry: any, index: number) => (
            <p key={index} style={{ color: entry.color }}>
              {`${entry.name}: ${formatCurrency(entry.value)}`}
            </p>
          ))}
        </div>
      )
    }
    return null
  }

  // Render trend icon
  const renderTrendIcon = (trend: 'up' | 'down' | 'flat') => {
    switch (trend) {
      case 'up':
        return <IconTrendingUp className="w-4 h-4 text-green-600" />
      case 'down':
        return <IconTrendingDown className="w-4 h-4 text-red-600" />
      default:
        return <IconMinus className="w-4 h-4 text-gray-500" />
    }
  }

  // Render chart based on selected type
  const renderChart = () => {
    const currentMetrics = metricCategories[activeTab as keyof typeof metricCategories] || []
    const visibleMetrics = currentMetrics.filter(m => selectedMetrics.includes(m.key))

    const chartProps = {
      width: '100%',
      height: 400,
      data: trendData,
      margin: { top: 5, right: 30, left: 20, bottom: 5 }
    }

    switch (chartType) {
      case 'bar':
        return (
          <ResponsiveContainer {...chartProps}>
            <BarChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" />
              <YAxis tickFormatter={(value) => formatCurrency(value)} />
              <Tooltip content={<CustomTooltip />} />
              <Legend />
              {visibleMetrics.map(metric => (
                <Bar
                  key={metric.key}
                  dataKey={metric.key}
                  fill={metric.color}
                  name={metric.name}
                />
              ))}
            </BarChart>
          </ResponsiveContainer>
        )
      
      case 'area':
        return (
          <ResponsiveContainer {...chartProps}>
            <AreaChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" />
              <YAxis tickFormatter={(value) => formatCurrency(value)} />
              <Tooltip content={<CustomTooltip />} />
              <Legend />
              {visibleMetrics.map(metric => (
                <Area
                  key={metric.key}
                  type="monotone"
                  dataKey={metric.key}
                  stroke={metric.color}
                  fill={metric.color}
                  fillOpacity={0.3}
                  name={metric.name}
                />
              ))}
            </AreaChart>
          </ResponsiveContainer>
        )
      
      default: // line
        return (
          <ResponsiveContainer {...chartProps}>
            <LineChart data={trendData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" />
              <YAxis tickFormatter={(value) => formatCurrency(value)} />
              <Tooltip content={<CustomTooltip />} />
              <Legend />
              {visibleMetrics.map(metric => (
                <Line
                  key={metric.key}
                  type="monotone"
                  dataKey={metric.key}
                  stroke={metric.color}
                  strokeWidth={2}
                  name={metric.name}
                  connectNulls={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        )
    }
  }

  // Handle metric selection
  const handleMetricToggle = (metricKey: string) => {
    setSelectedMetrics(prev => 
      prev.includes(metricKey)
        ? prev.filter(k => k !== metricKey)
        : [...prev, metricKey]
    )
  }

  return (
    <div className={`space-y-6 ${className}`}>
      {/* Header */}
      <Card>
        <CardHeader>
          <div className="flex items-start justify-between">
            <div className="space-y-2">
              <CardTitle className="text-xl">Financial Trend Analysis</CardTitle>
              <div className="flex items-center space-x-4 text-sm text-muted-foreground">
                <div className="flex items-center space-x-2">
                  <IconCalendar className="h-4 w-4" />
                  <span>{data.documents.length} periods analyzed</span>
                </div>
                <Badge variant="outline">{data.timeframe} data</Badge>
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <Select value={chartType} onValueChange={(value: any) => setChartType(value)}>
                <SelectTrigger className="w-32">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="line">
                    <div className="flex items-center space-x-2">
                      <IconChartLine className="w-4 h-4" />
                      <span>Line</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="bar">
                    <div className="flex items-center space-x-2">
                      <IconChartBar className="w-4 h-4" />
                      <span>Bar</span>
                    </div>
                  </SelectItem>
                  <SelectItem value="area">
                    <div className="flex items-center space-x-2">
                      <IconChartArea className="w-4 h-4" />
                      <span>Area</span>
                    </div>
                  </SelectItem>
                </SelectContent>
              </Select>
              
              {onExport && (
                <Button variant="outline" size="sm" onClick={onExport}>
                  <IconDownload className="w-4 h-4 mr-1" />
                  Export
                </Button>
              )}
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Trend Statistics Summary */}
      <Card>
        <CardHeader>
          <CardTitle>Trend Summary</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {Object.entries(trendStats).slice(0, 4).map(([key, stat]) => (
              <div key={key} className="text-center p-4 border rounded-lg">
                <div className="flex items-center justify-center space-x-2 mb-2">
                  {renderTrendIcon(stat.trend)}
                  <span className="font-medium text-sm">{stat.name}</span>
                </div>
                <div className="text-2xl font-bold">
                  {formatPercent(stat.changePercent)}
                </div>
                <div className="text-sm text-muted-foreground">
                  CAGR: {formatPercent(stat.cagr)}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Chart and Controls */}
      <Card>
        <CardContent className="pt-6">
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="revenue-profitability">Revenue & Profitability</TabsTrigger>
              <TabsTrigger value="assets-liabilities">Assets & Liabilities</TabsTrigger>
              <TabsTrigger value="liquidity-efficiency">Liquidity & Efficiency</TabsTrigger>
            </TabsList>
            
            <div className="mt-6 space-y-4">
              {/* Metric Selection */}
              <div className="flex flex-wrap gap-4">
                {metricCategories[activeTab as keyof typeof metricCategories]?.map(metric => (
                  <div key={metric.key} className="flex items-center space-x-2">
                    <Checkbox
                      id={metric.key}
                      checked={selectedMetrics.includes(metric.key)}
                      onCheckedChange={() => handleMetricToggle(metric.key)}
                    />
                    <label
                      htmlFor={metric.key}
                      className="text-sm font-medium leading-none peer-disabled:cursor-not-allowed peer-disabled:opacity-70"
                      style={{ color: metric.color }}
                    >
                      {metric.name}
                    </label>
                  </div>
                ))}
              </div>

              {/* Chart */}
              <div className="h-96">
                {renderChart()}
              </div>
            </div>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  )
}

export default TrendAnalysis