import React, { useState } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { 
  Table, 
  TableBody, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from '@/components/ui/table'
import { 
  IconFilter, 
  IconSortAscending, 
  IconSearch, 
  IconFileText,
  IconTrendingUp,
  IconTrendingDown,
  IconMinus,
  IconPercentage
} from '@tabler/icons-react'

interface FinancialAmount {
  value?: number
  currency?: string
  scale?: string
  raw_text?: string
}

interface IncomeStatementItem {
  key: string
  label: string
  category: string
  isTotal?: boolean
  isGrandTotal?: boolean
}

interface IncomeStatementLineItem {
  name: string
  current_period?: FinancialAmount
  prior_period?: FinancialAmount
  two_years_prior?: FinancialAmount
}

interface IncomeStatementData {
  // Revenue
  total_revenue?: IncomeStatementLineItem
  cost_of_revenue?: IncomeStatementLineItem
  gross_profit?: IncomeStatementLineItem
  
  // Operating Expenses
  research_and_development?: IncomeStatementLineItem
  sales_and_marketing?: IncomeStatementLineItem
  general_and_administrative?: IncomeStatementLineItem
  total_operating_expenses?: IncomeStatementLineItem
  
  // Operating Income
  operating_income?: IncomeStatementLineItem
  
  // Non-Operating Items
  interest_income?: IncomeStatementLineItem
  interest_expense?: IncomeStatementLineItem
  other_income_expense?: IncomeStatementLineItem
  total_non_operating_income?: IncomeStatementLineItem
  
  // Pre-tax and Tax
  income_before_taxes?: IncomeStatementLineItem
  total_income_tax_expense?: IncomeStatementLineItem
  
  // Net Income
  net_income?: IncomeStatementLineItem
  
  // Per Share Data
  basic_earnings_per_share?: IncomeStatementLineItem
  diluted_earnings_per_share?: IncomeStatementLineItem
  weighted_average_shares_basic?: IncomeStatementLineItem
  weighted_average_shares_diluted?: IncomeStatementLineItem
  
  // Metadata
  currency?: string
  scale?: string
  accounting_standard?: string
}

interface DocumentMetadata {
  currency_presentation?: string
  period_ended_on?: string
  period_type?: string
}

interface IncomeStatementViewerProps {
  data: IncomeStatementData
  metadata: DocumentMetadata
  onSourceReference?: (documentId: string) => void
}

const IncomeStatementViewer: React.FC<IncomeStatementViewerProps> = ({
  data,
  metadata,
  onSourceReference
}) => {
  const [searchTerm, setSearchTerm] = useState('')
  const [sortBy, setSortBy] = useState<'name' | 'current' | 'change'>('name')
  const [filterBy, setFilterBy] = useState<'all' | 'revenue' | 'expenses' | 'income' | 'per_share'>('all')
  const [showMultiPeriod, setShowMultiPeriod] = useState(true)
  const [showMargins, setShowMargins] = useState(true)

  const formatAmount = (amount?: FinancialAmount) => {
    if (!amount || amount.value === undefined || amount.value === null) {
      return { display: '--', value: 0, formatted: '--' }
    }
    
    const value = amount.value
    const scale = amount.scale || data.scale || 'thousands'
    const currency = amount.currency || data.currency || metadata.currency_presentation || 'USD'
    
    // Format the number based on scale
    let displayValue = value
    let scaleLabel = ''
    
    switch (scale.toLowerCase()) {
      case 'millions':
        scaleLabel = 'M'
        break
      case 'billions':
        scaleLabel = 'B'
        break
      case 'thousands':
      default:
        scaleLabel = 'K'
        break
    }
    
    const formatted = new Intl.NumberFormat('en-US', {
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(Math.abs(displayValue))
    
    const sign = value < 0 ? '-' : ''
    const display = `${sign}${currency} ${formatted}${scaleLabel}`
    
    return { display, value, formatted: `${sign}${formatted}` }
  }

  const calculateChange = (current?: FinancialAmount, prior?: FinancialAmount) => {
    if (!current?.value || !prior?.value) return null
    
    const change = current.value - prior.value
    const changePercent = (change / Math.abs(prior.value)) * 100
    
    return {
      absolute: change,
      percent: changePercent,
      isPositive: change > 0,
      isNegative: change < 0
    }
  }

  const calculateMargin = (numerator?: FinancialAmount, denominator?: FinancialAmount) => {
    if (!numerator?.value || !denominator?.value || denominator.value === 0) return null
    
    const margin = (numerator.value / denominator.value) * 100
    return margin
  }

  const getChangeIcon = (change: ReturnType<typeof calculateChange>) => {
    if (!change) return <IconMinus className="w-4 h-4 text-muted-foreground" />
    if (change.isPositive) return <IconTrendingUp className="w-4 h-4 text-green-600" />
    if (change.isNegative) return <IconTrendingDown className="w-4 h-4 text-red-600" />
    return <IconMinus className="w-4 h-4 text-muted-foreground" />
  }

  const getChangeDisplay = (change: ReturnType<typeof calculateChange>) => {
    if (!change) return '--'
    
    const absChange = formatAmount({ value: Math.abs(change.absolute) })
    const sign = change.isPositive ? '+' : '-'
    const color = change.isPositive ? 'text-green-600' : 'text-red-600'
    
    return (
      <span className={color}>
        {sign}{absChange.formatted} ({change.percent > 0 ? '+' : ''}{change.percent.toFixed(1)}%)
      </span>
    )
  }

  const getMarginDisplay = (margin: number | null) => {
    if (margin === null) return '--'
    
    const color = margin >= 0 ? 'text-green-600' : 'text-red-600'
    return (
      <span className={`${color} text-sm`}>
        {margin.toFixed(1)}%
      </span>
    )
  }

  // Group income statement items by category
  const revenueItems: IncomeStatementItem[] = [
    { key: 'total_revenue', label: 'Total Revenue', category: 'revenue', isTotal: true },
    { key: 'cost_of_revenue', label: 'Cost of Revenue', category: 'revenue' },
    { key: 'gross_profit', label: 'Gross Profit', category: 'revenue', isTotal: true }
  ]

  const expenseItems: IncomeStatementItem[] = [
    { key: 'research_and_development', label: 'Research and Development', category: 'expenses' },
    { key: 'sales_and_marketing', label: 'Sales and Marketing', category: 'expenses' },
    { key: 'general_and_administrative', label: 'General and Administrative', category: 'expenses' },
    { key: 'total_operating_expenses', label: 'Total Operating Expenses', category: 'expenses', isTotal: true }
  ]

  const incomeItems: IncomeStatementItem[] = [
    { key: 'operating_income', label: 'Operating Income', category: 'income', isTotal: true },
    { key: 'interest_income', label: 'Interest Income', category: 'income' },
    { key: 'interest_expense', label: 'Interest Expense', category: 'income' },
    { key: 'other_income_expense', label: 'Other Income (Expense)', category: 'income' },
    { key: 'total_non_operating_income', label: 'Total Non-Operating Income', category: 'income', isTotal: true },
    { key: 'income_before_taxes', label: 'Income Before Taxes', category: 'income', isTotal: true },
    { key: 'total_income_tax_expense', label: 'Income Tax Expense', category: 'income' },
    { key: 'net_income', label: 'Net Income', category: 'income', isGrandTotal: true }
  ]

  const perShareItems: IncomeStatementItem[] = [
    { key: 'basic_earnings_per_share', label: 'Basic Earnings Per Share', category: 'per_share' },
    { key: 'diluted_earnings_per_share', label: 'Diluted Earnings Per Share', category: 'per_share' },
    { key: 'weighted_average_shares_basic', label: 'Weighted Average Shares - Basic', category: 'per_share' },
    { key: 'weighted_average_shares_diluted', label: 'Weighted Average Shares - Diluted', category: 'per_share' }
  ]

  const allItems = [...revenueItems, ...expenseItems, ...incomeItems, ...perShareItems]

  const filteredItems = allItems.filter(item => {
    const matchesSearch = item.label.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesFilter = filterBy === 'all' || item.category === filterBy
    
    return matchesSearch && matchesFilter && data[item.key as keyof IncomeStatementData]
  })

  const hasMultiPeriodData = allItems.some(item => {
    const lineItem = data[item.key as keyof IncomeStatementData] as IncomeStatementLineItem
    return lineItem?.prior_period?.value !== undefined || lineItem?.two_years_prior?.value !== undefined
  })

  // Calculate key margins
  const grossMargin = calculateMargin(data.gross_profit?.current_period, data.total_revenue?.current_period)
  const operatingMargin = calculateMargin(data.operating_income?.current_period, data.total_revenue?.current_period)
  const netMargin = calculateMargin(data.net_income?.current_period, data.total_revenue?.current_period)

  return (
    <div className="space-y-4">
      {/* Controls */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center space-x-2">
              <span>Income Statement</span>
              <Badge variant="outline">
                {data.accounting_standard || 'US GAAP'}
              </Badge>
              {data.currency && (
                <Badge variant="outline">
                  {data.currency} {data.scale || 'thousands'}
                </Badge>
              )}
            </CardTitle>
            
            <div className="flex items-center space-x-2">
              <Button
                variant="outline"
                size="sm"
                onClick={() => setShowMargins(!showMargins)}
              >
                <IconPercentage className="w-4 h-4 mr-1" />
                {showMargins ? 'Hide' : 'Show'} Margins
              </Button>
              
              {hasMultiPeriodData && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setShowMultiPeriod(!showMultiPeriod)}
                >
                  {showMultiPeriod ? 'Single Period' : 'Multi-Period'}
                </Button>
              )}
              
              {onSourceReference && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => onSourceReference('document-id')}
                >
                  <IconFileText className="w-4 h-4 mr-1" />
                  Source
                </Button>
              )}
            </div>
          </div>
        </CardHeader>
        
        <CardContent>
          <div className="flex items-center space-x-4">
            <div className="flex-1">
              <div className="relative">
                <IconSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  placeholder="Search line items..."
                  value={searchTerm}
                  onChange={(e) => setSearchTerm(e.target.value)}
                  className="pl-10"
                />
              </div>
            </div>
            
            <Select value={filterBy} onValueChange={(value: unknown) => setFilterBy(value)}>
              <SelectTrigger className="w-40">
                <IconFilter className="w-4 h-4 mr-2" />
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Items</SelectItem>
                <SelectItem value="revenue">Revenue</SelectItem>
                <SelectItem value="expenses">Expenses</SelectItem>
                <SelectItem value="income">Income</SelectItem>
                <SelectItem value="per_share">Per Share</SelectItem>
              </SelectContent>
            </Select>
            
            <Select value={sortBy} onValueChange={(value: string) => setSortBy(value as 'name' | 'current' | 'change')}>
              <SelectTrigger className="w-40">
                <IconSortAscending className="w-4 h-4 mr-2" />
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="name">By Name</SelectItem>
                <SelectItem value="current">By Amount</SelectItem>
                <SelectItem value="change">By Change</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </CardContent>
      </Card>

      {/* Key Margins Summary */}
      {showMargins && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <IconPercentage className="h-5 w-5" />
              <span>Key Margins</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="text-center">
                <div className="text-sm text-muted-foreground">Gross Margin</div>
                <div className="text-2xl font-bold">
                  {getMarginDisplay(grossMargin)}
                </div>
              </div>
              <div className="text-center">
                <div className="text-sm text-muted-foreground">Operating Margin</div>
                <div className="text-2xl font-bold">
                  {getMarginDisplay(operatingMargin)}
                </div>
              </div>
              <div className="text-center">
                <div className="text-sm text-muted-foreground">Net Margin</div>
                <div className="text-2xl font-bold">
                  {getMarginDisplay(netMargin)}
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Income Statement Table */}
      <Card>
        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="w-1/2">Line Item</TableHead>
                  <TableHead className="text-right">
                    Current Period
                    {metadata.period_ended_on && (
                      <div className="text-xs text-muted-foreground font-normal">
                        {new Date(metadata.period_ended_on).toLocaleDateString()}
                      </div>
                    )}
                  </TableHead>
                  {showMargins && (
                    <TableHead className="text-right">Margin %</TableHead>
                  )}
                  {showMultiPeriod && hasMultiPeriodData && (
                    <>
                      <TableHead className="text-right">Prior Period</TableHead>
                      <TableHead className="text-right">Change</TableHead>
                      <TableHead className="text-right">Two Years Prior</TableHead>
                    </>
                  )}
                </TableRow>
              </TableHeader>
              <TableBody>
                {/* Revenue Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? (showMargins ? 6 : 5) : (showMargins ? 3 : 2)} className="font-semibold">
                    REVENUE
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'revenue')
                  .map(item => {
                    const lineItem = data[item.key as keyof IncomeStatementData] as IncomeStatementLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    // Calculate margin as percentage of revenue
                    const margin = item.key === 'total_revenue' ? 100 : 
                      calculateMargin(lineItem.current_period, data.total_revenue?.current_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} pl-4`}>
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {current.display}
                        </TableCell>
                        {showMargins && (
                          <TableCell className="text-right">
                            {getMarginDisplay(margin)}
                          </TableCell>
                        )}
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className="text-right font-mono">
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className="font-mono text-sm">
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className="text-right font-mono">
                              {twoYearsPrior.display}
                            </TableCell>
                          </>
                        )}
                      </TableRow>
                    )
                  })}

                {/* Spacer */}
                <TableRow>
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? (showMargins ? 6 : 5) : (showMargins ? 3 : 2)} className="h-4"></TableCell>
                </TableRow>

                {/* Operating Expenses Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? (showMargins ? 6 : 5) : (showMargins ? 3 : 2)} className="font-semibold">
                    OPERATING EXPENSES
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'expenses')
                  .map(item => {
                    const lineItem = data[item.key as keyof IncomeStatementData] as IncomeStatementLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    // Calculate margin as percentage of revenue
                    const margin = calculateMargin(lineItem.current_period, data.total_revenue?.current_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} pl-4`}>
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {current.display}
                        </TableCell>
                        {showMargins && (
                          <TableCell className="text-right">
                            {getMarginDisplay(margin)}
                          </TableCell>
                        )}
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className="text-right font-mono">
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className="font-mono text-sm">
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className="text-right font-mono">
                              {twoYearsPrior.display}
                            </TableCell>
                          </>
                        )}
                      </TableRow>
                    )
                  })}

                {/* Spacer */}
                <TableRow>
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? (showMargins ? 6 : 5) : (showMargins ? 3 : 2)} className="h-4"></TableCell>
                </TableRow>

                {/* Income Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? (showMargins ? 6 : 5) : (showMargins ? 3 : 2)} className="font-semibold">
                    INCOME
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'income')
                  .map(item => {
                    const lineItem = data[item.key as keyof IncomeStatementData] as IncomeStatementLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    // Calculate margin as percentage of revenue
                    const margin = calculateMargin(lineItem.current_period, data.total_revenue?.current_period)
                    
                    return (
                      <TableRow key={item.key} className={
                        item.isGrandTotal ? 'border-t-4 border-b-2 font-bold bg-muted/50' :
                        item.isTotal ? 'border-t-2 font-medium' : ''
                      }>
                        <TableCell className={`${item.isGrandTotal ? 'font-bold' : item.isTotal ? 'font-semibold' : ''} pl-4`}>
                          {item.label}
                        </TableCell>
                        <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-bold' : item.isTotal ? 'font-semibold' : ''}`}>
                          {current.display}
                        </TableCell>
                        {showMargins && (
                          <TableCell className="text-right">
                            {getMarginDisplay(margin)}
                          </TableCell>
                        )}
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-bold' : item.isTotal ? 'font-semibold' : ''}`}>
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className={`font-mono text-sm ${item.isGrandTotal ? 'font-bold' : item.isTotal ? 'font-semibold' : ''}`}>
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-bold' : item.isTotal ? 'font-semibold' : ''}`}>
                              {twoYearsPrior.display}
                            </TableCell>
                          </>
                        )}
                      </TableRow>
                    )
                  })}

                {/* Spacer */}
                <TableRow>
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? (showMargins ? 6 : 5) : (showMargins ? 3 : 2)} className="h-4"></TableCell>
                </TableRow>

                {/* Per Share Data Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? (showMargins ? 6 : 5) : (showMargins ? 3 : 2)} className="font-semibold">
                    PER SHARE DATA
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'per_share')
                  .map(item => {
                    const lineItem = data[item.key as keyof IncomeStatementData] as IncomeStatementLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key}>
                        <TableCell className="pl-4">
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {item.key.includes('shares') ? current.formatted : current.display}
                        </TableCell>
                        {showMargins && (
                          <TableCell className="text-right">
                            --
                          </TableCell>
                        )}
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className="text-right font-mono">
                              {item.key.includes('shares') ? prior.formatted : prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className="font-mono text-sm">
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className="text-right font-mono">
                              {item.key.includes('shares') ? twoYearsPrior.formatted : twoYearsPrior.display}
                            </TableCell>
                          </>
                        )}
                      </TableRow>
                    )
                  })}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default IncomeStatementViewer