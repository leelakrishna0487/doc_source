import React, { useState, useMemo } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { Checkbox } from '@/components/ui/checkbox'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { 
  IconSearch, 
  IconDownload,
  IconTrash,
  IconEye,
  IconFileText,
  IconFile,
  IconDots,
  IconRefresh,
  IconTag
} from '@tabler/icons-react'
import type { DocumentMetadata } from '@/types/document'
import { toast } from 'sonner'

interface DocumentManagementProps {
  documents: DocumentMetadata[]
  onRemoveDocument: (documentId: string) => void
  onRefreshDocuments: () => void
  onViewResults?: (documentId: string) => void
  className?: string
}

type DocumentStatus = 'all' | 'uploaded' | 'processing' | 'completed' | 'failed'
type DocumentType = 'all' | 'pdf' | 'docx' | 'doc' | 'txt' | 'xls' | 'xlsx'

const DocumentManagement: React.FC<DocumentManagementProps> = ({
  documents,
  onRemoveDocument,
  onRefreshDocuments,
  onViewResults,
  className
}) => {
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState<DocumentStatus>('all')
  const [typeFilter, setTypeFilter] = useState<DocumentType>('all')
  const [selectedDocuments, setSelectedDocuments] = useState<string[]>([])
  const [sortBy, setSortBy] = useState<'name' | 'uploadedAt' | 'size'>('uploadedAt')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('desc')

  // Filter and sort documents
  const filteredDocuments = useMemo(() => {
    let filtered = documents.filter(doc => {
      // Search filter
      const matchesSearch = doc.name.toLowerCase().includes(searchQuery.toLowerCase())
      
      // Status filter
      const matchesStatus = statusFilter === 'all' || doc.status === statusFilter
      
      // Type filter
      const matchesType = typeFilter === 'all' || 
        (typeFilter === 'pdf' && doc.type === 'application/pdf') ||
        (typeFilter === 'docx' && doc.type === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') ||
        (typeFilter === 'doc' && doc.type === 'application/msword') ||
        (typeFilter === 'txt' && doc.type === 'text/plain') ||
        (typeFilter === 'xls' && doc.type === 'application/vnd.ms-excel') ||
        (typeFilter === 'xlsx' && doc.type === 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
      
      return matchesSearch && matchesStatus && matchesType
    })

    // Sort documents
    filtered.sort((a, b) => {
      let comparison = 0
      
      switch (sortBy) {
        case 'name':
          comparison = a.name.localeCompare(b.name)
          break
        case 'uploadedAt':
          comparison = new Date(a.uploadedAt).getTime() - new Date(b.uploadedAt).getTime()
          break
        case 'size':
          comparison = a.size - b.size
          break
      }
      
      return sortOrder === 'asc' ? comparison : -comparison
    })

    return filtered
  }, [documents, searchQuery, statusFilter, typeFilter, sortBy, sortOrder])

  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      setSelectedDocuments(filteredDocuments.map(doc => doc.id))
    } else {
      setSelectedDocuments([])
    }
  }

  const handleSelectDocument = (documentId: string, checked: boolean) => {
    if (checked) {
      setSelectedDocuments(prev => [...prev, documentId])
    } else {
      setSelectedDocuments(prev => prev.filter(id => id !== documentId))
    }
  }

  const handleBatchDelete = () => {
    if (selectedDocuments.length === 0) return
    
    selectedDocuments.forEach(id => onRemoveDocument(id))
    setSelectedDocuments([])
    toast.success(`Deleted ${selectedDocuments.length} document${selectedDocuments.length > 1 ? 's' : ''}`)
  }

  const handleBatchDownload = () => {
    if (selectedDocuments.length === 0) return
    
    // In a real app, this would trigger a batch download
    toast.success(`Downloading ${selectedDocuments.length} document${selectedDocuments.length > 1 ? 's' : ''}`)
  }

  const getFileIcon = (type: string) => {
    if (type === 'application/pdf') {
      return <IconFile className="h-4 w-4 text-red-500" />
    }
    return <IconFileText className="h-4 w-4 text-blue-500" />
  }

  const getStatusBadge = (status: string) => {
    const variants = {
      uploaded: 'secondary',
      processing: 'default',
      completed: 'default',
      failed: 'destructive'
    } as const

    const colors = {
      uploaded: 'bg-blue-500',
      processing: 'bg-yellow-500',
      completed: 'bg-green-500',
      failed: 'bg-red-500'
    }

    return (
      <Badge 
        variant={variants[status as keyof typeof variants] || 'secondary'}
        className={status === 'completed' ? colors.completed : undefined}
      >
        {status}
      </Badge>
    )
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  return (
    <Card className={className}>
      <CardHeader>
        <div className="flex items-center justify-between">
          <CardTitle className="flex items-center space-x-2">
            <IconFileText className="h-5 w-5" />
            <span>Document Management</span>
          </CardTitle>
          <div className="flex items-center space-x-2">
            <Button
              variant="outline"
              size="sm"
              onClick={onRefreshDocuments}
            >
              <IconRefresh className="h-4 w-4 mr-2" />
              Refresh
            </Button>
            {selectedDocuments.length > 0 && (
              <>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={handleBatchDownload}
                >
                  <IconDownload className="h-4 w-4 mr-2" />
                  Download ({selectedDocuments.length})
                </Button>
                <Button
                  variant="destructive"
                  size="sm"
                  onClick={handleBatchDelete}
                >
                  <IconTrash className="h-4 w-4 mr-2" />
                  Delete ({selectedDocuments.length})
                </Button>
              </>
            )}
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Filters and Search */}
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="flex-1">
            <div className="relative">
              <IconSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                placeholder="Search documents..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
              />
            </div>
          </div>
          
          <div className="flex gap-2">
            <Select value={statusFilter} onValueChange={(value: DocumentStatus) => setStatusFilter(value)}>
              <SelectTrigger className="w-[140px]">
                <SelectValue placeholder="Status" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="uploaded">Uploaded</SelectItem>
                <SelectItem value="processing">Processing</SelectItem>
                <SelectItem value="completed">Completed</SelectItem>
                <SelectItem value="failed">Failed</SelectItem>
              </SelectContent>
            </Select>

            <Select value={typeFilter} onValueChange={(value: DocumentType) => setTypeFilter(value)}>
              <SelectTrigger className="w-[120px]">
                <SelectValue placeholder="Type" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Types</SelectItem>
                <SelectItem value="pdf">PDF</SelectItem>
                <SelectItem value="docx">DOCX</SelectItem>
                <SelectItem value="doc">DOC</SelectItem>
                <SelectItem value="txt">TXT</SelectItem>
                <SelectItem value="xls">XLS</SelectItem>
                <SelectItem value="xlsx">XLSX</SelectItem>
              </SelectContent>
            </Select>

            <Select value={`${sortBy}-${sortOrder}`} onValueChange={(value) => {
              const [field, order] = value.split('-')
              setSortBy(field as typeof sortBy)
              setSortOrder(order as typeof sortOrder)
            }}>
              <SelectTrigger className="w-[140px]">
                <SelectValue placeholder="Sort by" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="uploadedAt-desc">Newest First</SelectItem>
                <SelectItem value="uploadedAt-asc">Oldest First</SelectItem>
                <SelectItem value="name-asc">Name A-Z</SelectItem>
                <SelectItem value="name-desc">Name Z-A</SelectItem>
                <SelectItem value="size-desc">Largest First</SelectItem>
                <SelectItem value="size-asc">Smallest First</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Document Table */}
        {filteredDocuments.length > 0 ? (
          <div className="border rounded-lg">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead className="w-12">
                    <Checkbox
                      checked={selectedDocuments.length === filteredDocuments.length}
                      onCheckedChange={handleSelectAll}
                    />
                  </TableHead>
                  <TableHead>Document</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead>Size</TableHead>
                  <TableHead>Uploaded</TableHead>
                  <TableHead className="w-12"></TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredDocuments.map((doc) => (
                  <TableRow key={doc.id}>
                    <TableCell>
                      <Checkbox
                        checked={selectedDocuments.includes(doc.id)}
                        onCheckedChange={(checked) => handleSelectDocument(doc.id, checked as boolean)}
                      />
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center space-x-3">
                        {getFileIcon(doc.type)}
                        <div>
                          <p className="font-medium">{doc.name}</p>
                          <p className="text-sm text-muted-foreground">
                            {doc.type.split('/')[1]?.toUpperCase() || 'Unknown'}
                          </p>
                        </div>
                      </div>
                    </TableCell>
                    <TableCell>
                      {getStatusBadge(doc.status)}
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {formatFileSize(doc.size)}
                    </TableCell>
                    <TableCell className="text-sm text-muted-foreground">
                      {formatDate(doc.uploadedAt)}
                    </TableCell>
                    <TableCell>
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="sm">
                            <IconDots className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          {doc.status === 'completed' && onViewResults && (
                            <>
                              <DropdownMenuItem onClick={() => onViewResults(doc.id)}>
                                <IconEye className="h-4 w-4 mr-2" />
                                View Results
                              </DropdownMenuItem>
                              <DropdownMenuSeparator />
                            </>
                          )}
                          <DropdownMenuItem>
                            <IconEye className="h-4 w-4 mr-2" />
                            View Details
                          </DropdownMenuItem>
                          <DropdownMenuItem>
                            <IconDownload className="h-4 w-4 mr-2" />
                            Download
                          </DropdownMenuItem>
                          <DropdownMenuItem>
                            <IconTag className="h-4 w-4 mr-2" />
                            Add Tags
                          </DropdownMenuItem>
                          <DropdownMenuSeparator />
                          <DropdownMenuItem 
                            className="text-red-600"
                            onClick={() => onRemoveDocument(doc.id)}
                          >
                            <IconTrash className="h-4 w-4 mr-2" />
                            Delete
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </div>
        ) : (
          <div className="text-center py-12">
            <IconFileText className="mx-auto h-12 w-12 text-muted-foreground/50 mb-4" />
            <p className="text-lg font-medium text-muted-foreground mb-2">
              {documents.length === 0 ? 'No documents uploaded' : 'No documents match your filters'}
            </p>
            <p className="text-sm text-muted-foreground">
              {documents.length === 0 
                ? 'Upload your first financial document to get started'
                : 'Try adjusting your search or filter criteria'
              }
            </p>
          </div>
        )}

        {/* Summary */}
        {documents.length > 0 && (
          <div className="flex items-center justify-between text-sm text-muted-foreground pt-4 border-t">
            <p>
              Showing {filteredDocuments.length} of {documents.length} documents
              {selectedDocuments.length > 0 && ` (${selectedDocuments.length} selected)`}
            </p>
            <p>
              Total size: {formatFileSize(documents.reduce((sum, doc) => sum + doc.size, 0))}
            </p>
          </div>
        )}
      </CardContent>
    </Card>
  )
}

export default DocumentManagement