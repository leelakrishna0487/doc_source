export interface DocumentFile {
  id: string
  name: string
  size: number
  type: string
  lastModified: number
  file?: File
}

export interface DocumentUploadProgress {
  fileId: string
  progress: number
  status: 'pending' | 'uploading' | 'processing' | 'completed' | 'error'
  error?: string
}

export interface DocumentMetadata {
  id: string
  name: string
  size: number
  type: string
  uploadedAt: string
  status: 'uploaded' | 'processing' | 'completed' | 'failed'
  extractedData?: any
  processingLogs?: string[]
}

export interface DocumentUploadResponse {
  id: string
  name: string
  status: string
  message?: string
}

export const SUPPORTED_FILE_TYPES = {
  'application/pdf': '.pdf',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
  'application/msword': '.doc',
  'text/plain': '.txt',
  'application/vnd.ms-excel': '.xls',
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': '.xlsx'
} as const

export const MAX_FILE_SIZE = 50 * 1024 * 1024 // 50MB
export const MAX_FILES = 10