import React, { useState, useMemo } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { 
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Progress } from '@/components/ui/progress'
import { 
  IconCalculator,
  IconTrendingUp,
  IconTrendingDown,
  IconMinus,
  IconInfoCircle,
  IconDownload,
  IconAlertTriangle
} from '@tabler/icons-react'
import { FinancialResultsData } from './FinancialResultsViewer'

export interface FinancialRatiosProps {
  data: FinancialResultsData[]
  industryBenchmarks?: Record<string, { min: number; max: number; median: number }>
  onExport?: () => void
  className?: string
}

interface FinancialRatio {
  name: string
  value: number | null
  formula: string
  description: string
  category: 'liquidity' | 'profitability' | 'leverage' | 'efficiency' | 'valuation'
  benchmark?: { min: number; max: number; median: number }
  trend?: 'up' | 'down' | 'flat'
  interpretation: 'good' | 'average' | 'poor' | 'unknown'
}

const FinancialRatios: React.FC<FinancialRatiosProps> = ({
  data,
  industryBenchmarks = {},
  onExport,
  className = ''
}) => {
  const [activeTab, setActiveTab] = useState('liquidity')
  const [selectedPeriod, setSelectedPeriod] = useState(0) // Index of selected document
  const [comparisonMode, setComparisonMode] = useState<'single' | 'trend'>('single')

  // Helper function to extract financial values
  const getValue = (doc: FinancialResultsData, statement: 'balance_sheet' | 'income_statement', field: string): number | null => {
    const statementData = doc[statement]
    if (!statementData || !statementData[field]) return null
    return statementData[field]?.current_period?.value || null
  }

  // Calculate financial ratios for a single document
  const calculateRatios = (doc: FinancialResultsData): Record<string, FinancialRatio> => {
    const ratios: Record<string, FinancialRatio> = {}

    // Extract key financial values
    const currentAssets = getValue(doc, 'balance_sheet', 'total_current_assets')
    const currentLiabilities = getValue(doc, 'balance_sheet', 'total_current_liabilities')
    const totalAssets = getValue(doc, 'balance_sheet', 'total_assets')
    const totalLiabilities = getValue(doc, 'balance_sheet', 'total_liabilities')
    const totalEquity = getValue(doc, 'balance_sheet', 'total_stockholders_equity')
    const cash = getValue(doc, 'balance_sheet', 'cash_and_cash_equivalents')
    const inventory = getValue(doc, 'balance_sheet', 'inventory_total')
    const accountsReceivable = getValue(doc, 'balance_sheet', 'accounts_receivable_net')
    const longTermDebt = getValue(doc, 'balance_sheet', 'long_term_debt')
    
    const revenue = getValue(doc, 'income_statement', 'total_revenue')
    const grossProfit = getValue(doc, 'income_statement', 'gross_profit')
    const operatingIncome = getValue(doc, 'income_statement', 'operating_income')
    const netIncome = getValue(doc, 'income_statement', 'net_income')
    const costOfRevenue = getValue(doc, 'income_statement', 'cost_of_revenue')

    // Helper function to determine interpretation
    const getInterpretation = (value: number | null, benchmark?: { min: number; max: number; median: number }): 'good' | 'average' | 'poor' | 'unknown' => {
      if (value === null || !benchmark) return 'unknown'
      
      if (value >= benchmark.median) return 'good'
      if (value >= benchmark.min) return 'average'
      return 'poor'
    }

    // Liquidity Ratios
    if (currentAssets !== null && currentLiabilities !== null && currentLiabilities !== 0) {
      ratios.current_ratio = {
        name: 'Current Ratio',
        value: currentAssets / currentLiabilities,
        formula: 'Current Assets / Current Liabilities',
        description: 'Measures ability to pay short-term obligations',
        category: 'liquidity',
        benchmark: industryBenchmarks.current_ratio,
        interpretation: getInterpretation(currentAssets / currentLiabilities, industryBenchmarks.current_ratio)
      }
    }

    if (cash !== null && currentLiabilities !== null && currentLiabilities !== 0) {
      ratios.cash_ratio = {
        name: 'Cash Ratio',
        value: cash / currentLiabilities,
        formula: 'Cash & Cash Equivalents / Current Liabilities',
        description: 'Measures ability to pay short-term debt with cash',
        category: 'liquidity',
        benchmark: industryBenchmarks.cash_ratio,
        interpretation: getInterpretation(cash / currentLiabilities, industryBenchmarks.cash_ratio)
      }
    }

    if (currentAssets !== null && inventory !== null && currentLiabilities !== null && currentLiabilities !== 0) {
      const quickAssets = currentAssets - (inventory || 0)
      ratios.quick_ratio = {
        name: 'Quick Ratio',
        value: quickAssets / currentLiabilities,
        formula: '(Current Assets - Inventory) / Current Liabilities',
        description: 'Measures ability to pay short-term obligations without selling inventory',
        category: 'liquidity',
        benchmark: industryBenchmarks.quick_ratio,
        interpretation: getInterpretation(quickAssets / currentLiabilities, industryBenchmarks.quick_ratio)
      }
    }

    // Profitability Ratios
    if (grossProfit !== null && revenue !== null && revenue !== 0) {
      ratios.gross_margin = {
        name: 'Gross Profit Margin',
        value: (grossProfit / revenue) * 100,
        formula: '(Gross Profit / Revenue) × 100',
        description: 'Percentage of revenue retained after cost of goods sold',
        category: 'profitability',
        benchmark: industryBenchmarks.gross_margin,
        interpretation: getInterpretation((grossProfit / revenue) * 100, industryBenchmarks.gross_margin)
      }
    }

    if (operatingIncome !== null && revenue !== null && revenue !== 0) {
      ratios.operating_margin = {
        name: 'Operating Profit Margin',
        value: (operatingIncome / revenue) * 100,
        formula: '(Operating Income / Revenue) × 100',
        description: 'Percentage of revenue retained after operating expenses',
        category: 'profitability',
        benchmark: industryBenchmarks.operating_margin,
        interpretation: getInterpretation((operatingIncome / revenue) * 100, industryBenchmarks.operating_margin)
      }
    }

    if (netIncome !== null && revenue !== null && revenue !== 0) {
      ratios.net_margin = {
        name: 'Net Profit Margin',
        value: (netIncome / revenue) * 100,
        formula: '(Net Income / Revenue) × 100',
        description: 'Percentage of revenue retained as profit',
        category: 'profitability',
        benchmark: industryBenchmarks.net_margin,
        interpretation: getInterpretation((netIncome / revenue) * 100, industryBenchmarks.net_margin)
      }
    }

    if (netIncome !== null && totalAssets !== null && totalAssets !== 0) {
      ratios.roa = {
        name: 'Return on Assets (ROA)',
        value: (netIncome / totalAssets) * 100,
        formula: '(Net Income / Total Assets) × 100',
        description: 'Efficiency of asset utilization to generate profit',
        category: 'profitability',
        benchmark: industryBenchmarks.roa,
        interpretation: getInterpretation((netIncome / totalAssets) * 100, industryBenchmarks.roa)
      }
    }

    if (netIncome !== null && totalEquity !== null && totalEquity !== 0) {
      ratios.roe = {
        name: 'Return on Equity (ROE)',
        value: (netIncome / totalEquity) * 100,
        formula: '(Net Income / Stockholders Equity) × 100',
        description: 'Return generated on shareholders equity',
        category: 'profitability',
        benchmark: industryBenchmarks.roe,
        interpretation: getInterpretation((netIncome / totalEquity) * 100, industryBenchmarks.roe)
      }
    }

    // Leverage Ratios
    if (totalLiabilities !== null && totalAssets !== null && totalAssets !== 0) {
      ratios.debt_to_assets = {
        name: 'Debt-to-Assets Ratio',
        value: (totalLiabilities / totalAssets) * 100,
        formula: '(Total Liabilities / Total Assets) × 100',
        description: 'Percentage of assets financed by debt',
        category: 'leverage',
        benchmark: industryBenchmarks.debt_to_assets,
        interpretation: getInterpretation((totalLiabilities / totalAssets) * 100, industryBenchmarks.debt_to_assets)
      }
    }

    if (totalLiabilities !== null && totalEquity !== null && totalEquity !== 0) {
      ratios.debt_to_equity = {
        name: 'Debt-to-Equity Ratio',
        value: totalLiabilities / totalEquity,
        formula: 'Total Liabilities / Stockholders Equity',
        description: 'Amount of debt relative to equity',
        category: 'leverage',
        benchmark: industryBenchmarks.debt_to_equity,
        interpretation: getInterpretation(totalLiabilities / totalEquity, industryBenchmarks.debt_to_equity)
      }
    }

    if (totalEquity !== null && totalAssets !== null && totalAssets !== 0) {
      ratios.equity_ratio = {
        name: 'Equity Ratio',
        value: (totalEquity / totalAssets) * 100,
        formula: '(Stockholders Equity / Total Assets) × 100',
        description: 'Percentage of assets financed by equity',
        category: 'leverage',
        benchmark: industryBenchmarks.equity_ratio,
        interpretation: getInterpretation((totalEquity / totalAssets) * 100, industryBenchmarks.equity_ratio)
      }
    }

    // Efficiency Ratios
    if (revenue !== null && totalAssets !== null && totalAssets !== 0) {
      ratios.asset_turnover = {
        name: 'Asset Turnover',
        value: revenue / totalAssets,
        formula: 'Revenue / Total Assets',
        description: 'Efficiency of asset utilization to generate sales',
        category: 'efficiency',
        benchmark: industryBenchmarks.asset_turnover,
        interpretation: getInterpretation(revenue / totalAssets, industryBenchmarks.asset_turnover)
      }
    }

    if (revenue !== null && accountsReceivable !== null && accountsReceivable !== 0) {
      ratios.receivables_turnover = {
        name: 'Receivables Turnover',
        value: revenue / accountsReceivable,
        formula: 'Revenue / Accounts Receivable',
        description: 'How quickly company collects receivables',
        category: 'efficiency',
        benchmark: industryBenchmarks.receivables_turnover,
        interpretation: getInterpretation(revenue / accountsReceivable, industryBenchmarks.receivables_turnover)
      }
    }

    if (costOfRevenue !== null && inventory !== null && inventory !== 0) {
      ratios.inventory_turnover = {
        name: 'Inventory Turnover',
        value: costOfRevenue / inventory,
        formula: 'Cost of Revenue / Inventory',
        description: 'How quickly company sells inventory',
        category: 'efficiency',
        benchmark: industryBenchmarks.inventory_turnover,
        interpretation: getInterpretation(costOfRevenue / inventory, industryBenchmarks.inventory_turnover)
      }
    }

    return ratios
  }

  // Calculate ratios for all documents
  const allRatios = useMemo(() => {
    return data.map(doc => calculateRatios(doc))
  }, [data, industryBenchmarks])

  // Get ratios for selected period
  const currentRatios = allRatios[selectedPeriod] || {}

  // Filter ratios by category
  const getRatiosByCategory = (category: string) => {
    return Object.entries(currentRatios).filter(([_, ratio]) => ratio.category === category)
  }

  // Format ratio value for display
  const formatRatioValue = (ratio: FinancialRatio): string => {
    if (ratio.value === null) return 'N/A'
    
    if (ratio.name.includes('Margin') || ratio.name.includes('ROA') || ratio.name.includes('ROE') || 
        ratio.name.includes('Ratio') && ratio.name.includes('Assets')) {
      return `${ratio.value.toFixed(1)}%`
    }
    
    return ratio.value.toFixed(2)
  }

  // Get interpretation color
  const getInterpretationColor = (interpretation: string) => {
    switch (interpretation) {
      case 'good': return 'text-green-600'
      case 'average': return 'text-yellow-600'
      case 'poor': return 'text-red-600'
      default: return 'text-gray-500'
    }
  }

  // Get interpretation badge
  const getInterpretationBadge = (interpretation: string) => {
    const variants = {
      good: 'default',
      average: 'secondary',
      poor: 'destructive',
      unknown: 'outline'
    } as const
    
    return <Badge variant={variants[interpretation as keyof typeof variants]}>{interpretation.toUpperCase()}</Badge>
  }

  // Render benchmark comparison
  const renderBenchmarkComparison = (ratio: FinancialRatio) => {
    if (!ratio.benchmark || ratio.value === null) return null
    
    const { min, max, median } = ratio.benchmark
    const value = ratio.value
    
    // Calculate position on scale (0-100)
    const position = Math.max(0, Math.min(100, ((value - min) / (max - min)) * 100))
    
    return (
      <div className="space-y-2">
        <div className="flex justify-between text-xs text-muted-foreground">
          <span>Min: {min.toFixed(1)}</span>
          <span>Median: {median.toFixed(1)}</span>
          <span>Max: {max.toFixed(1)}</span>
        </div>
        <div className="relative">
          <Progress value={position} className="h-2" />
          <div 
            className="absolute top-0 w-1 h-2 bg-blue-600"
            style={{ left: `${((median - min) / (max - min)) * 100}%` }}
          />
        </div>
      </div>
    )
  }

  // Render ratio table
  const renderRatioTable = (category: string, title: string) => {
    const categoryRatios = getRatiosByCategory(category)
    
    if (categoryRatios.length === 0) {
      return (
        <div className="text-center py-8 text-muted-foreground">
          <IconCalculator className="h-12 w-12 mx-auto mb-4 opacity-50" />
          <p>No {title.toLowerCase()} ratios available</p>
        </div>
      )
    }

    return (
      <div className="space-y-4">
        <h3 className="text-lg font-semibold">{title}</h3>
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead>Ratio</TableHead>
              <TableHead className="text-right">Value</TableHead>
              <TableHead className="text-center">Performance</TableHead>
              <TableHead>Industry Benchmark</TableHead>
              <TableHead>Description</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {categoryRatios.map(([key, ratio]) => (
              <TableRow key={key}>
                <TableCell>
                  <div className="space-y-1">
                    <div className="font-medium">{ratio.name}</div>
                    <div className="text-xs text-muted-foreground">{ratio.formula}</div>
                  </div>
                </TableCell>
                <TableCell className="text-right font-mono">
                  {formatRatioValue(ratio)}
                </TableCell>
                <TableCell className="text-center">
                  {getInterpretationBadge(ratio.interpretation)}
                </TableCell>
                <TableCell>
                  {renderBenchmarkComparison(ratio)}
                </TableCell>
                <TableCell className="text-sm text-muted-foreground">
                  {ratio.description}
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
              <CardTitle className="text-xl">Financial Ratio Analysis</CardTitle>
              <div className="text-sm text-muted-foreground">
                Comprehensive financial ratio analysis with industry benchmarks
              </div>
            </div>
            
            <div className="flex items-center space-x-2">
              <Select 
                value={selectedPeriod.toString()} 
                onValueChange={(value) => setSelectedPeriod(parseInt(value))}
              >
                <SelectTrigger className="w-48">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {data.map((doc, index) => (
                    <SelectItem key={index} value={index.toString()}>
                      {doc.document_metadata.period_ended_on || `Period ${index + 1}`}
                    </SelectItem>
                  ))}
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

      {/* Ratio Analysis */}
      <Card>
        <CardContent className="pt-6">
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid w-full grid-cols-4">
              <TabsTrigger value="liquidity">Liquidity</TabsTrigger>
              <TabsTrigger value="profitability">Profitability</TabsTrigger>
              <TabsTrigger value="leverage">Leverage</TabsTrigger>
              <TabsTrigger value="efficiency">Efficiency</TabsTrigger>
            </TabsList>
            
            <div className="mt-6">
              <TabsContent value="liquidity">
                {renderRatioTable('liquidity', 'Liquidity Ratios')}
              </TabsContent>
              
              <TabsContent value="profitability">
                {renderRatioTable('profitability', 'Profitability Ratios')}
              </TabsContent>
              
              <TabsContent value="leverage">
                {renderRatioTable('leverage', 'Leverage Ratios')}
              </TabsContent>
              
              <TabsContent value="efficiency">
                {renderRatioTable('efficiency', 'Efficiency Ratios')}
              </TabsContent>
            </div>
          </Tabs>
        </CardContent>
      </Card>

      {/* Benchmark Information */}
      {Object.keys(industryBenchmarks).length === 0 && (
        <Alert>
          <IconInfoCircle className="h-4 w-4" />
          <AlertDescription>
            Industry benchmarks are not available. Ratio analysis is based on absolute values only.
            Consider adding industry benchmark data for more comprehensive analysis.
          </AlertDescription>
        </Alert>
      )}
    </div>
  )
}

export default FinancialRatios