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
  IconCash
} from '@tabler/icons-react'

interface FinancialAmount {
  value?: number
  currency?: string
  scale?: string
  raw_text?: string
}

interface CashFlowItem {
  key: string
  label: string
  category: string
  isTotal?: boolean
  isGrandTotal?: boolean
}

interface CashFlowLineItem {
  name: string
  current_period?: FinancialAmount
  prior_period?: FinancialAmount
  two_years_prior?: FinancialAmount
}

interface CashFlowData {
  // Operating Activities
  net_income?: CashFlowLineItem
  depreciation_and_amortization?: CashFlowLineItem
  stock_based_compensation?: CashFlowLineItem
  deferred_tax_expense?: CashFlowLineItem
  changes_in_accounts_receivable?: CashFlowLineItem
  changes_in_inventory?: CashFlowLineItem
  changes_in_accounts_payable?: CashFlowLineItem
  changes_in_accrued_liabilities?: CashFlowLineItem
  other_operating_activities?: CashFlowLineItem
  net_cash_from_operating_activities?: CashFlowLineItem
  
  // Investing Activities
  capital_expenditures?: CashFlowLineItem
  acquisitions?: CashFlowLineItem
  purchases_of_investments?: CashFlowLineItem
  sales_of_investments?: CashFlowLineItem
  other_investing_activities?: CashFlowLineItem
  net_cash_from_investing_activities?: CashFlowLineItem
  
  // Financing Activities
  proceeds_from_debt?: CashFlowLineItem
  repayment_of_debt?: CashFlowLineItem
  proceeds_from_stock_issuance?: CashFlowLineItem
  stock_repurchases?: CashFlowLineItem
  dividends_paid?: CashFlowLineItem
  other_financing_activities?: CashFlowLineItem
  net_cash_from_financing_activities?: CashFlowLineItem
  
  // Net Change and Cash Balances
  net_change_in_cash?: CashFlowLineItem
  cash_beginning_of_period?: CashFlowLineItem
  cash_end_of_period?: CashFlowLineItem
  
  // Supplemental Information
  cash_paid_for_interest?: CashFlowLineItem
  cash_paid_for_taxes?: CashFlowLineItem
  
  // Metadata
  currency?: string
  scale?: string
  accounting_standard?: string
  method?: string // 'direct' or 'indirect'
}

interface DocumentMetadata {
  currency_presentation?: string
  period_ended_on?: string
  period_type?: string
}

interface CashFlowViewerProps {
  data: CashFlowData
  metadata: DocumentMetadata
  onSourceReference?: (documentId: string) => void
}

const CashFlowViewer: React.FC<CashFlowViewerProps> = ({
  data,
  metadata,
  onSourceReference
}) => {
  const [searchTerm, setSearchTerm] = useState('')
  const [sortBy, setSortBy] = useState<'name' | 'current' | 'change'>('name')
  const [filterBy, setFilterBy] = useState<'all' | 'operating' | 'investing' | 'financing' | 'supplemental'>('all')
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

  // Group cash flow items by category
  const operatingItems: CashFlowItem[] = [
    { key: 'net_income', label: 'Net Income', category: 'operating' },
    { key: 'depreciation_and_amortization', label: 'Depreciation and Amortization', category: 'operating' },
    { key: 'stock_based_compensation', label: 'Stock-based Compensation', category: 'operating' },
    { key: 'deferred_tax_expense', label: 'Deferred Tax Expense', category: 'operating' },
    { key: 'changes_in_accounts_receivable', label: 'Changes in Accounts Receivable', category: 'operating' },
    { key: 'changes_in_inventory', label: 'Changes in Inventory', category: 'operating' },
    { key: 'changes_in_accounts_payable', label: 'Changes in Accounts Payable', category: 'operating' },
    { key: 'changes_in_accrued_liabilities', label: 'Changes in Accrued Liabilities', category: 'operating' },
    { key: 'other_operating_activities', label: 'Other Operating Activities', category: 'operating' },
    { key: 'net_cash_from_operating_activities', label: 'Net Cash from Operating Activities', category: 'operating', isTotal: true }
  ]

  const investingItems: CashFlowItem[] = [
    { key: 'capital_expenditures', label: 'Capital Expenditures', category: 'investing' },
    { key: 'acquisitions', label: 'Acquisitions', category: 'investing' },
    { key: 'purchases_of_investments', label: 'Purchases of Investments', category: 'investing' },
    { key: 'sales_of_investments', label: 'Sales of Investments', category: 'investing' },
    { key: 'other_investing_activities', label: 'Other Investing Activities', category: 'investing' },
    { key: 'net_cash_from_investing_activities', label: 'Net Cash from Investing Activities', category: 'investing', isTotal: true }
  ]

  const financingItems: CashFlowItem[] = [
    { key: 'proceeds_from_debt', label: 'Proceeds from Debt', category: 'financing' },
    { key: 'repayment_of_debt', label: 'Repayment of Debt', category: 'financing' },
    { key: 'proceeds_from_stock_issuance', label: 'Proceeds from Stock Issuance', category: 'financing' },
    { key: 'stock_repurchases', label: 'Stock Repurchases', category: 'financing' },
    { key: 'dividends_paid', label: 'Dividends Paid', category: 'financing' },
    { key: 'other_financing_activities', label: 'Other Financing Activities', category: 'financing' },
    { key: 'net_cash_from_financing_activities', label: 'Net Cash from Financing Activities', category: 'financing', isTotal: true }
  ]

  const netChangeItems: CashFlowItem[] = [
    { key: 'net_change_in_cash', label: 'Net Change in Cash and Cash Equivalents', category: 'net_change', isGrandTotal: true },
    { key: 'cash_beginning_of_period', label: 'Cash and Cash Equivalents, Beginning of Period', category: 'net_change' },
    { key: 'cash_end_of_period', label: 'Cash and Cash Equivalents, End of Period', category: 'net_change', isGrandTotal: true }
  ]

  const supplementalItems: CashFlowItem[] = [
    { key: 'cash_paid_for_interest', label: 'Cash Paid for Interest', category: 'supplemental' },
    { key: 'cash_paid_for_taxes', label: 'Cash Paid for Income Taxes', category: 'supplemental' }
  ]

  const allItems = [...operatingItems, ...investingItems, ...financingItems, ...netChangeItems, ...supplementalItems]

  const filteredItems = allItems.filter(item => {
    const matchesSearch = item.label.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesFilter = filterBy === 'all' || item.category === filterBy
    
    return matchesSearch && matchesFilter && data[item.key as keyof CashFlowData]
  })

  const hasMultiPeriodData = allItems.some(item => {
    const lineItem = data[item.key as keyof CashFlowData] as CashFlowLineItem
    return lineItem?.prior_period?.value !== undefined || lineItem?.two_years_prior?.value !== undefined
  })

  // Calculate key cash flow metrics
  const operatingCash = data.net_cash_from_operating_activities?.current_period?.value || 0
  const investingCash = data.net_cash_from_investing_activities?.current_period?.value || 0
  const financingCash = data.net_cash_from_financing_activities?.current_period?.value || 0
  const freeCashFlow = operatingCash + (data.capital_expenditures?.current_period?.value || 0)

  return (
    <div className="space-y-4">
      {/* Controls */}
      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="flex items-center space-x-2">
              <span>Cash Flow Statement</span>
              <Badge variant="outline">
                {data.method === 'direct' ? 'Direct Method' : 'Indirect Method'}
              </Badge>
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
                <SelectItem value="operating">Operating</SelectItem>
                <SelectItem value="investing">Investing</SelectItem>
                <SelectItem value="financing">Financing</SelectItem>
                <SelectItem value="supplemental">Supplemental</SelectItem>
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

      {/* Cash Flow Summary */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <IconCash className="h-5 w-5" />
            <span>Cash Flow Summary</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="text-sm text-muted-foreground">Operating Cash Flow</div>
              <div className={`text-2xl font-bold ${operatingCash >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {formatAmount({ value: operatingCash }).formatted}
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm text-muted-foreground">Investing Cash Flow</div>
              <div className={`text-2xl font-bold ${investingCash >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {formatAmount({ value: investingCash }).formatted}
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm text-muted-foreground">Financing Cash Flow</div>
              <div className={`text-2xl font-bold ${financingCash >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {formatAmount({ value: financingCash }).formatted}
              </div>
            </div>
            <div className="text-center">
              <div className="text-sm text-muted-foreground">Free Cash Flow</div>
              <div className={`text-2xl font-bold ${freeCashFlow >= 0 ? 'text-green-600' : 'text-red-600'}`}>
                {formatAmount({ value: freeCashFlow }).formatted}
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Cash Flow Statement Table */}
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
                {/* Operating Activities Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-semibold">
                    CASH FLOWS FROM OPERATING ACTIVITIES
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'operating')
                  .map(item => {
                    const lineItem = data[item.key as keyof CashFlowData] as CashFlowLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium bg-muted/25' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} ${item.isTotal ? 'pl-4' : 'pl-8'}`}>
                          {item.label}
                        </TableCell>
                        <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
                          {current.display}
                        </TableCell>
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className={`font-mono text-sm ${item.isTotal ? 'font-semibold' : ''}`}>
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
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

                {/* Investing Activities Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-semibold">
                    CASH FLOWS FROM INVESTING ACTIVITIES
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'investing')
                  .map(item => {
                    const lineItem = data[item.key as keyof CashFlowData] as CashFlowLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium bg-muted/25' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} ${item.isTotal ? 'pl-4' : 'pl-8'}`}>
                          {item.label}
                        </TableCell>
                        <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
                          {current.display}
                        </TableCell>
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className={`font-mono text-sm ${item.isTotal ? 'font-semibold' : ''}`}>
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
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

                {/* Financing Activities Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-semibold">
                    CASH FLOWS FROM FINANCING ACTIVITIES
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'financing')
                  .map(item => {
                    const lineItem = data[item.key as keyof CashFlowData] as CashFlowLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={item.isTotal ? 'border-t-2 font-medium bg-muted/25' : ''}>
                        <TableCell className={`${item.isTotal ? 'font-semibold' : ''} ${item.isTotal ? 'pl-4' : 'pl-8'}`}>
                          {item.label}
                        </TableCell>
                        <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
                          {current.display}
                        </TableCell>
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className={`font-mono text-sm ${item.isTotal ? 'font-semibold' : ''}`}>
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className={`text-right font-mono ${item.isTotal ? 'font-semibold' : ''}`}>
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

                {/* Net Change Section */}
                <TableRow className="bg-muted/50">
                  <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-semibold">
                    NET CHANGE IN CASH AND CASH EQUIVALENTS
                  </TableCell>
                </TableRow>
                
                {filteredItems
                  .filter(item => item.category === 'net_change')
                  .map(item => {
                    const lineItem = data[item.key as keyof CashFlowData] as CashFlowLineItem
                    if (!lineItem) return null
                    
                    const current = formatAmount(lineItem.current_period)
                    const prior = formatAmount(lineItem.prior_period)
                    const twoYearsPrior = formatAmount(lineItem.two_years_prior)
                    const change = calculateChange(lineItem.current_period, lineItem.prior_period)
                    
                    return (
                      <TableRow key={item.key} className={
                        item.isGrandTotal ? 'border-t-2 border-b-2 font-bold bg-muted/50' : ''
                      }>
                        <TableCell className={`${item.isGrandTotal ? 'font-bold' : ''} pl-4`}>
                          {item.label}
                        </TableCell>
                        <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-bold' : ''}`}>
                          {current.display}
                        </TableCell>
                        {showMultiPeriod && hasMultiPeriodData && (
                          <>
                            <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-bold' : ''}`}>
                              {prior.display}
                            </TableCell>
                            <TableCell className="text-right">
                              <div className="flex items-center justify-end space-x-1">
                                {getChangeIcon(change)}
                                <span className={`font-mono text-sm ${item.isGrandTotal ? 'font-bold' : ''}`}>
                                  {getChangeDisplay(change)}
                                </span>
                              </div>
                            </TableCell>
                            <TableCell className={`text-right font-mono ${item.isGrandTotal ? 'font-bold' : ''}`}>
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

                {/* Supplemental Information Section */}
                {filteredItems.some(item => item.category === 'supplemental') && (
                  <>
                    <TableRow className="bg-muted/50">
                      <TableCell colSpan={showMultiPeriod && hasMultiPeriodData ? 5 : 2} className="font-semibold">
                        SUPPLEMENTAL CASH FLOW INFORMATION
                      </TableCell>
                    </TableRow>
                    
                    {filteredItems
                      .filter(item => item.category === 'supplemental')
                      .map(item => {
                        const lineItem = data[item.key as keyof CashFlowData] as CashFlowLineItem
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
                  </>
                )}
              </TableBody>
            </Table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default CashFlowViewer