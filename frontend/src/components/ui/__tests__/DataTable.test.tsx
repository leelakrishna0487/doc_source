import { render, screen, fireEvent } from '@testing-library/react'
import { DataTable } from '../DataTable'
import type { Column } from '../DataTable'

interface TestData {
  id: number
  name: string
  status: string
}

const mockData: TestData[] = [
  { id: 1, name: 'Item 1', status: 'active' },
  { id: 2, name: 'Item 2', status: 'inactive' },
]

const mockColumns: Column<TestData>[] = [
  { key: 'id', header: 'ID' },
  { key: 'name', header: 'Name' },
  { 
    key: 'status', 
    header: 'Status',
    render: (value) => <span className="status-badge">{value}</span>
  },
]

describe('DataTable', () => {
  it('renders table with data', () => {
    render(<DataTable data={mockData} columns={mockColumns} />)
    
    expect(screen.getByText('ID')).toBeInTheDocument()
    expect(screen.getByText('Name')).toBeInTheDocument()
    expect(screen.getByText('Status')).toBeInTheDocument()
    expect(screen.getByText('Item 1')).toBeInTheDocument()
    expect(screen.getByText('Item 2')).toBeInTheDocument()
  })

  it('shows loading state', () => {
    render(<DataTable data={[]} columns={mockColumns} loading />)
    expect(screen.getByText('Loading...')).toBeInTheDocument()
  })

  it('shows empty message when no data', () => {
    render(<DataTable data={[]} columns={mockColumns} />)
    expect(screen.getByText('No data available')).toBeInTheDocument()
  })

  it('shows custom empty message', () => {
    render(
      <DataTable 
        data={[]} 
        columns={mockColumns} 
        emptyMessage="No items found" 
      />
    )
    expect(screen.getByText('No items found')).toBeInTheDocument()
  })

  it('handles row clicks', () => {
    const handleRowClick = vi.fn()
    render(
      <DataTable 
        data={mockData} 
        columns={mockColumns} 
        onRowClick={handleRowClick} 
      />
    )
    
    const firstRow = screen.getByText('Item 1').closest('tr')
    fireEvent.click(firstRow!)
    
    expect(handleRowClick).toHaveBeenCalledWith(mockData[0])
  })

  it('renders custom cell content', () => {
    render(<DataTable data={mockData} columns={mockColumns} />)
    
    const statusBadges = document.querySelectorAll('.status-badge')
    expect(statusBadges).toHaveLength(2)
    expect(statusBadges[0]).toHaveTextContent('active')
    expect(statusBadges[1]).toHaveTextContent('inactive')
  })
})