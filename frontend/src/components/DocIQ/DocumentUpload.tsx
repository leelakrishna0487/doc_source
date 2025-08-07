import React, { useState, useCallback, useRef } from 'react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { Badge } from '@/components/ui/badge'
import { 
  IconUpload, 
  IconX, 
  IconCheck, 
  IconAlertCircle,
  IconFileText,
  IconFile
} from '@tabler/icons-react'
import { toast } from 'sonner'
import type { 
  DocumentFile, 
  DocumentUploadProgress
} from '@/types/document'
import { 
  SUPPORTED_FILE_TYPES, 
  MAX_FILE_SIZE, 
  MAX_FILES 
} from '@/types/document'

interface DocumentUploadProps {
  onUploadComplete?: (files: DocumentFile[]) => void
  onUploadProgress?: (progress: DocumentUploadProgress[]) => void
  className?: string
}

const DocumentUpload: React.FC<DocumentUploadProps> = ({
  onUploadComplete,
  onUploadProgress,
  className
}) => {
  const [files, setFiles] = useState<DocumentFile[]>([])
  const [uploadProgress, setUploadProgress] = useState<DocumentUploadProgress[]>([])
  const [isDragOver, setIsDragOver] = useState(false)
  const fileInputRef = useRef<HTMLInputElement>(null)

  const validateFile = (file: File): string | null => {
    // Check file type
    if (!Object.keys(SUPPORTED_FILE_TYPES).includes(file.type)) {
      return `Unsupported file type: ${file.type}`
    }

    // Check file size
    if (file.size > MAX_FILE_SIZE) {
      return `File too large: ${(file.size / 1024 / 1024).toFixed(1)}MB (max ${MAX_FILE_SIZE / 1024 / 1024}MB)`
    }

    return null
  }

  const processFiles = useCallback((fileList: FileList | File[]) => {
    const newFiles: DocumentFile[] = []
    const errors: string[] = []

    Array.from(fileList).forEach((file) => {
      // Check if we've reached the maximum number of files
      if (files.length + newFiles.length >= MAX_FILES) {
        errors.push(`Maximum ${MAX_FILES} files allowed`)
        return
      }

      // Check if file already exists
      if (files.some(f => f.name === file.name && f.size === file.size)) {
        errors.push(`File "${file.name}" already added`)
        return
      }

      // Validate file
      const validationError = validateFile(file)
      if (validationError) {
        errors.push(`${file.name}: ${validationError}`)
        return
      }

      // Add valid file
      const documentFile: DocumentFile = {
        id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        name: file.name,
        size: file.size,
        type: file.type,
        lastModified: file.lastModified,
        file
      }

      newFiles.push(documentFile)
    })

    // Show errors if any
    if (errors.length > 0) {
      errors.forEach(error => toast.error(error))
    }

    // Add valid files
    if (newFiles.length > 0) {
      setFiles(prev => [...prev, ...newFiles])
      toast.success(`Added ${newFiles.length} file${newFiles.length > 1 ? 's' : ''}`)
    }
  }, [files])

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
    
    const droppedFiles = e.dataTransfer.files
    if (droppedFiles.length > 0) {
      processFiles(droppedFiles)
    }
  }, [processFiles])

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = e.target.files
    if (selectedFiles && selectedFiles.length > 0) {
      processFiles(selectedFiles)
    }
    // Reset input value to allow selecting the same file again
    if (fileInputRef.current) {
      fileInputRef.current.value = ''
    }
  }, [processFiles])

  const removeFile = useCallback((fileId: string) => {
    setFiles(prev => prev.filter(f => f.id !== fileId))
    setUploadProgress(prev => prev.filter(p => p.fileId !== fileId))
  }, [])

  const simulateUpload = useCallback(async (file: DocumentFile) => {
    const progressUpdate: DocumentUploadProgress = {
      fileId: file.id,
      progress: 0,
      status: 'uploading'
    }

    setUploadProgress(prev => [...prev.filter(p => p.fileId !== file.id), progressUpdate])

    // Simulate upload progress
    for (let progress = 0; progress <= 100; progress += 10) {
      await new Promise(resolve => setTimeout(resolve, 100))
      
      setUploadProgress(prev => 
        prev.map(p => 
          p.fileId === file.id 
            ? { ...p, progress, status: progress === 100 ? 'processing' : 'uploading' }
            : p
        )
      )
    }

    // Simulate processing
    await new Promise(resolve => setTimeout(resolve, 1000))
    
    setUploadProgress(prev => 
      prev.map(p => 
        p.fileId === file.id 
          ? { ...p, status: 'completed' }
          : p
      )
    )

    onUploadProgress?.(uploadProgress)
  }, [uploadProgress, onUploadProgress])

  const uploadFiles = useCallback(async () => {
    if (files.length === 0) return

    try {
      // Start uploads for all files
      const uploadPromises = files.map(file => simulateUpload(file))
      await Promise.all(uploadPromises)

      toast.success(`Successfully uploaded ${files.length} file${files.length > 1 ? 's' : ''}`)
      onUploadComplete?.(files)
      
      // Clear files after successful upload
      setFiles([])
      setUploadProgress([])
    } catch (error) {
      toast.error('Upload failed. Please try again.')
      console.error('Upload error:', error)
    }
  }, [files, simulateUpload, onUploadComplete])

  const getFileIcon = (type: string) => {
    if (type === 'application/pdf') {
      return <IconFile className="h-4 w-4 text-red-500" />
    }
    return <IconFileText className="h-4 w-4 text-blue-500" />
  }

  const getProgressStatus = (fileId: string) => {
    return uploadProgress.find(p => p.fileId === fileId)
  }

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  return (
    <Card className={className}>
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <IconUpload className="h-5 w-5" />
          <span>Upload Financial Documents</span>
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Drop Zone */}
        <div
          className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
            isDragOver
              ? 'border-primary bg-primary/5'
              : 'border-muted-foreground/25 hover:border-muted-foreground/50'
          }`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <IconUpload className="mx-auto h-12 w-12 text-muted-foreground/50 mb-4" />
          <p className="text-sm text-muted-foreground mb-2">
            Drag and drop your financial documents here
          </p>
          <p className="text-xs text-muted-foreground mb-4">
            Supports PDF, DOCX, DOC, TXT, XLS, XLSX (max {MAX_FILE_SIZE / 1024 / 1024}MB each)
          </p>
          <Button 
            variant="outline" 
            onClick={() => fileInputRef.current?.click()}
            disabled={files.length >= MAX_FILES}
          >
            Browse Files
          </Button>
          <input
            ref={fileInputRef}
            type="file"
            multiple
            accept={Object.values(SUPPORTED_FILE_TYPES).join(',')}
            onChange={handleFileSelect}
            className="hidden"
          />
        </div>

        {/* File List */}
        {files.length > 0 && (
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <h4 className="text-sm font-medium">
                Selected Files ({files.length}/{MAX_FILES})
              </h4>
              <Button 
                size="sm" 
                onClick={uploadFiles}
                disabled={uploadProgress.some(p => p.status === 'uploading' || p.status === 'processing')}
              >
                Upload All
              </Button>
            </div>
            
            <div className="space-y-2 max-h-60 overflow-y-auto">
              {files.map((file) => {
                const progress = getProgressStatus(file.id)
                
                return (
                  <div key={file.id} className="flex items-center space-x-3 p-3 border rounded-lg">
                    <div className="flex-shrink-0">
                      {getFileIcon(file.type)}
                    </div>
                    
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <p className="text-sm font-medium truncate">{file.name}</p>
                        <div className="flex items-center space-x-2">
                          {progress && (
                            <>
                              {progress.status === 'completed' && (
                                <Badge variant="default" className="bg-green-500">
                                  <IconCheck className="h-3 w-3 mr-1" />
                                  Complete
                                </Badge>
                              )}
                              {progress.status === 'error' && (
                                <Badge variant="destructive">
                                  <IconAlertCircle className="h-3 w-3 mr-1" />
                                  Error
                                </Badge>
                              )}
                              {(progress.status === 'uploading' || progress.status === 'processing') && (
                                <Badge variant="secondary">
                                  {progress.status === 'uploading' ? 'Uploading' : 'Processing'}
                                </Badge>
                              )}
                            </>
                          )}
                          
                          <Button
                            size="sm"
                            variant="ghost"
                            onClick={() => removeFile(file.id)}
                            disabled={progress?.status === 'uploading' || progress?.status === 'processing'}
                          >
                            <IconX className="h-4 w-4" />
                          </Button>
                        </div>
                      </div>
                      
                      <div className="flex items-center justify-between mt-1">
                        <p className="text-xs text-muted-foreground">
                          {formatFileSize(file.size)}
                        </p>
                        
                        {progress && (progress.status === 'uploading' || progress.status === 'processing') && (
                          <div className="flex items-center space-x-2 flex-1 ml-4">
                            <Progress value={progress.progress} className="flex-1" />
                            <span className="text-xs text-muted-foreground min-w-[3rem]">
                              {progress.progress}%
                            </span>
                          </div>
                        )}
                      </div>
                      
                      {progress?.error && (
                        <p className="text-xs text-red-500 mt-1">{progress.error}</p>
                      )}
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        )}

        {/* Upload Instructions */}
        <div className="text-xs text-muted-foreground space-y-1">
          <p>• Supported formats: PDF, DOCX, DOC, TXT, XLS, XLSX</p>
          <p>• Maximum file size: {MAX_FILE_SIZE / 1024 / 1024}MB per file</p>
          <p>• Maximum files: {MAX_FILES} files at once</p>
        </div>
      </CardContent>
    </Card>
  )
}

export default DocumentUpload