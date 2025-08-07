import { describe, it, expect } from 'vitest'
import FinancialResultsViewer from '../FinancialResultsViewer'
import BalanceSheetViewer from '../BalanceSheetViewer'
import IncomeStatementViewer from '../IncomeStatementViewer'
import CashFlowViewer from '../CashFlowViewer'
import MetadataViewer from '../MetadataViewer'
import ValidationStatusIndicator from '../ValidationStatusIndicator'

describe('Financial Components Import Test', () => {
  it('should import all components correctly', () => {
    expect(FinancialResultsViewer).toBeDefined()
    expect(BalanceSheetViewer).toBeDefined()
    expect(IncomeStatementViewer).toBeDefined()
    expect(CashFlowViewer).toBeDefined()
    expect(MetadataViewer).toBeDefined()
    expect(ValidationStatusIndicator).toBeDefined()
  })

  it('should have correct component types', () => {
    expect(typeof FinancialResultsViewer).toBe('function')
    expect(typeof BalanceSheetViewer).toBe('function')
    expect(typeof IncomeStatementViewer).toBe('function')
    expect(typeof CashFlowViewer).toBe('function')
    expect(typeof MetadataViewer).toBe('function')
    expect(typeof ValidationStatusIndicator).toBe('function')
  })
})