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
  IconMinus
} from '@tabler/icons-react'

interface FinancialAmount {
  value?: number
  currency?: string
  scale?: string
  raw_text?: string
}

interface BalanceSheetItem {
  key: string
  label: string
  category: string
  isTotal?: boolean
  isGrandTotal?: boolean
}

interface BalanceSheetLineItem {
  name: string
  current_period?: FinancialAmount
  prior_period?: FinancialAmount
  two_years_prior?: FinancialAmount
}

interface BalanceSheetData {
  // Current Assets
  cash_and_cash_equivalents?: BalanceSheetLineItem
  short_term_investments?: BalanceSheetLineItem
  accounts_receivable_net?: BalanceSheetLineItem
  inventory_total?: BalanceSheetLineItem
  prepaid_expenses?: BalanceSheetLineItem
  other_current_assets?: BalanceSheetLineItem
  total_current_assets?: BalanceSheetLineItem
  
  // Non-Current Assets
  property_plant_equipment_net?: BalanceSheetLineItem
  goodwill?: BalanceSheetLineItem
  intangible_assets_net?: BalanceSheetLineItem
  long_term_investments?: BalanceSheetLineItem
  other_non_current_assets?: BalanceSheetLineItem
  total_non_current_assets?: BalanceSheetLineItem
  total_assets?: BalanceSheetLineItem
  
  // Current Liabilities
  accounts_payable?: BalanceSheetLineItem
  accrued_liabilities?: BalanceSheetLineItem
  short_term_debt?: BalanceSheetLineItem
  current_portion_long_term_debt?: BalanceSheetLineItem
  other_current_liabilities?: BalanceSheetLineItem
  total_current_liabilities?: BalanceSheetLineItem
  
  // Non-Current Liabilities
  long_term_debt?: BalanceSheetLineItem
  deferred_tax_liabilities?: BalanceSheetLineItem
  other_non_current_liabilities?: BalanceSheetLineItem
  total_non_current_liabilities?: BalanceSheetLineItem
  total_liabilities?: BalanceSheetLineItem
  
  // Stockholders' Equity
  common_stock?: BalanceSheetLineItem
  additional_paid_in_capital?: BalanceSheetLineItem
  retained_earnings?: BalanceSheetLineItem
  accumulated_other_comprehensive_income?: BalanceSheetLineItem
  treasury_stock?: BalanceSheetLineItem
  total_stockholders_equity?: BalanceSheetLineItem
  total_liabilities_and_equity?: BalanceSheetLineItem
  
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

interface BalanceSheetViewerProps {
  data: BalanceSheetData
  metadata: DocumentMetadata
  onSourceReference?: (documentId: string) => void
}

const BalanceSheetViewer: React.FC<BalanceSheetViewerProps> = ({
  data,
  metadata,
  onSourceReference
}) => {
  const [searchTerm, setSearchTerm] = useState('')
  const [sortBy, setSortBy] = useState<'name' | 'current' | 'change'>('name')
  const [filterBy, setFilterBy] = useState<'all' | 'assets' | 'liabilities' | 'equity'>('all')
  const [showMultiPeriod, setShowMultiPeriod] = useState(true)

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

  // Group balance sheet items by category
  const assetItems: BalanceSheetItem[] = [
    { key: 'cash_and_cash_equivalents', label: 'Cash and Cash Equivalents', category: 'current_assets', isTotal: false },
    { key: 'short_term_investments', label: 'Short-term Investments', category: 'current_assets' },
    { key: 'accounts_receivable_net', label: 'Accounts Receivable, Net', category: 'current_assets' },
    { key: 'inventory_total', label: 'Inventory', category: 'current_assets' },
    { key: 'prepaid_expenses', label: 'Prepaid Expenses', category: 'current_assets' },
    { key: 'other_current_assets', label: 'Other Current Assets', category: 'current_assets' },
    { key: 'total_current_assets', label: 'Total Current Assets', category: 'current_assets', isTotal: true },
    { key: 'property_plant_equipment_net', label: 'Property, Plant & Equipment, Net', category: 'non_current_assets' },
    { key: 'goodwill', label: 'Goodwill', category: 'non_current_assets' },
    { key: 'intangible_assets_net', label: 'Intangible Assets, Net', category: 'non_current_assets' },
    { key: 'long_term_investments', label: 'Long-term Investments', category: 'non_current_assets' },
    { key: 'other_non_current_assets', label: 'Other Non-current Assets', category: 'non_current_assets' },
    { key: 'total_non_current_assets', label: 'Total Non-current Assets', category: 'non_current_assets', isTotal: true },
    { key: 'total_assets', label: 'TOTAL ASSETS', category: 'assets', isGrandTotal: true }
  ]

  const liabilityItems: BalanceSheetItem[] = [
    { key: 'accounts_payable', label: 'Accounts Payable', category: 'current_liabilities' },
    { key: 'accrued_liabilities', label: 'Accrued Liabilities', category: 'current_liabilities' },
    { key: 'short_term_debt', label: 'Short-term Debt', category: 'current_liabilities' },
    { key: 'current_portion_long_term_debt', label: 'Current Portion of Long-term Debt', category: 'current_liabilities' },
    { key: 'other_current_liabilities', label: 'Other Current Liabilities', category: 'current_liabilities' },
    { key: 'total_current_liabilities', label: 'Total Current Liabilities', category: 'current_liabilities', isTotal: true },
    { key: 'long_term_debt', label: 'Long-term Debt', category: 'non_current_liabilities' },
    { key: 'deferred_tax_liabilities', label: 'Deferred Tax Liabilities', category: 'non_current_liabilities' },
    { key: 'other_non_current_liabilities', label: 'Other Non-current Liabilities', category: 'non_current_liabilities' },
    { key: 'total_non_current_liabilities', label: 'Total Non-current Liabilities', category: 'non_current_liabilities', isTotal: true },
    { key: 'total_liabilities', label: 'TOTAL LIABILITIES', category: 'liabilities', isGrandTotal: true }
  ]

  const equityItems: BalanceSheetItem[] = [
    { key: 'common_stock', label: 'Common Stock', category: 'equity' },
    { key: 'additional_paid_in_capital', label: 'Additional Paid-in Capital', category: 'equity' },
    { key: 'retained_earnings', label: 'Retained Earnings', category: 'equity' },
    { key: 'accumulated_other_comprehensive_income', label: 'Accumulated Other Comprehensive Income', category: 'equity' },
    { key: 'treasury_stock', label: 'Treasury Stock', category: 'equity' },
    { key: 'total_stockholders_equity', label: 'TOTAL STOCKHOLDERS\' EQUITY', category: 'equity', isGrandTotal: true },
    { key: 'total_liabilities_and_equity', label: 'TOTAL LIABILITIES AND EQUITY', category: 'total', isGrandTotal: true }
  ]

  const allItems = [...assetItems, ...liabilityItems, ...equityItems]

  const filteredItems = allItems.filter(item => {
    const matchesSearch = item.label.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesFilter = filterBy === 'all' || 
      (filterBy === 'assets' && (item.category.includes('assets') || item.category === 'assets')) ||
      (filterBy === 'liabilities' && (item.category.includes('liabilities') || item.category === 'liabilities')) ||
      (filterBy === 'equity' && (item.category === 'equity' || item.category === 'total'))
    
    return matchesSearch && matchesFilter && data[item.key as keyof BalanceSheetData]
  })

  const hasMultiPeriodData = allItems.some(item => {
    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
    return lineItem?.prior_period?.value !== undefined || lineItem?.two_years_prior?.value !== undefined
  })

  return (
    <div className="space-y-4">
      {/* Controls */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center space-x-2">
              <span>Balance Sheet</span>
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
                <SelectItem value="assets">Assets</SelectItem>
                <SelectItem value="liabilities">Liabilities</SelectItem>
                <SelectItem value="equity">Equity</SelectItem>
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

      {/* Balance Sheet Table */}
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
                {/* Assets Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-semibold">
                    ASSETS
                  </TableCell>
                </TableRow>
                
                {/* Current Assets */}
                <TableRow className="bg-muted/25">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-medium pl-4">
                    Current Assets
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'current_assets')
                  .map(item => {
                    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} ${item.isTotal ? 'pl-4' : 'pl-8'}`}>
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {current.display}
                        </TableCell>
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
                
                {/* Non-Current Assets */}
                <TableRow className="bg-muted/25">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-medium pl-4">
                    Non-current Assets
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'non_current_assets')
                  .map(item => {
                    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} ${item.isTotal ? 'pl-4' : 'pl-8'}`}>
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {current.display}
                        </TableCell>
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
                
                {/* Total Assets */}
                {filteredItems
                  .filter(item => item.category === 'assets')
                  .map(item => {
                    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className="border-t-4 border-b-2 font-bold bg-muted/50">
                        <TableCell className="font-bold">
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono font-bold">
                          {current.display}
                        </TableCell>
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className="text-right font-mono font-bold">
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className="font-mono text-sm font-bold">
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className="text-right font-mono font-bold">
                              {twoYearsPrior.display}
                            </TableCell>
                          </>
                        )}
                      </TableRow>
                    )
                  })}

                {/* Spacer */}
                <TableRow>
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="h-4"></TableCell>
                </TableRow>

                {/* Liabilities Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-semibold">
                    LIABILITIES AND STOCKHOLDERS' EQUITY
                  </TableCell>
                </TableRow>
                
                {/* Current Liabilities */}
                <TableRow className="bg-muted/25">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-medium pl-4">
                    Current Liabilities
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'current_liabilities')
                  .map(item => {
                    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} ${item.isTotal ? 'pl-4' : 'pl-8'}`}>
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {current.display}
                        </TableCell>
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
                
                {/* Non-Current Liabilities */}
                <TableRow className="bg-muted/25">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-medium pl-4">
                    Non-current Liabilities
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'non_current_liabilities')
                  .map(item => {
                    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} ${item.isTotal ? 'pl-4' : 'pl-8'}`}>
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono">
                          {current.display}
                        </TableCell>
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
                
                {/* Total Liabilities */}
                {filteredItems
                  .filter(item => item.category === 'liabilities')
                  .map(item => {
                    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className="border-t-2 font-semibold bg-muted/25">
                        <TableCell className="font-semibold pl-4">
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono font-semibold">
                          {current.display}
                        </TableCell>
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className="text-right font-mono font-semibold">
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className="font-mono text-sm font-semibold">
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className="text-right font-mono font-semibold">
                              {twoYearsPrior.display}
                            </TableCell>
                          </>
                        )}
                      </TableRow>
                    )
                  })}

                {/* Stockholders' Equity */}
                <TableRow className="bg-muted/25">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-medium pl-4">
                    Stockholders' Equity
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'equity')
                  .map(item => {
                    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isGrandTotal ? 'border-t-2 font-semibold bg-muted/25' : ''}>
                        <TableCell className={`${item.isGrandTotal ? 'font-semibold pl-4' : 'pl-8'}`}>
                          {item.label}
                        </TableCell>
                        <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-semibold' : ''}`}>
                          {current.display}
                        </TableCell>
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-semibold' : ''}`}>
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className={`font-mono text-sm ${item.isGrandTotal ? 'font-semibold' : ''}`}>
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-semibold' : ''}`}>
                              {twoYearsPrior.display}
                            </TableCell>
                          </>
                        )}
                      </TableRow>
                    )
                  })}

                {/* Total Liabilities and Equity */}
                {filteredItems
                  .filter(item => item.category === 'total')
                  .map(item => {
                    const lineItem = data[item.key as keyof BalanceSheetData] as BalanceSheetLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className="border-t-4 border-b-2 font-bold bg-muted/50">
                        <TableCell className="font-bold">
                          {item.label}
                        </TableCell>
                        <TableCell className="text-right font-mono font-bold">
                          {current.display}
                        </TableCell>
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className="text-right font-mono font-bold">
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className="font-mono text-sm font-bold">
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className="text-right font-mono font-bold">
                              {twoYearsPrior.display}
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

export default BalanceSheetViewer