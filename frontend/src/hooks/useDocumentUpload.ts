import { useState, useCallback } from 'react'
import type { DocumentFile, DocumentUploadProgress, DocumentMetadata } from '@/types/document'
import { dociqApi, type DocumentUploadProgress as APIProgress } from '../services/dociqApi'
import { toast } from 'sonner'

interface UseDocumentUploadReturn {
  uploadedDocuments: DocumentMetadata[]
  isUploading: boolean
  uploadProgress: DocumentUploadProgress[]
  uploadDocuments: (files: DocumentFile[]) => Promise<void>
  removeDocument: (documentId: string) => Promise<void>
  refreshDocuments: () => Promise<void>
}

export const useDocumentUpload = (): UseDocumentUploadReturn => {
  const [uploadedDocuments, setUploadedDocuments] = useState<DocumentMetadata[]>([])
  const [isUploading, setIsUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState<DocumentUploadProgress[]>([])

  const uploadDocuments = useCallback(async (files: DocumentFile[]) => {
    setIsUploading(true)
    
    try {
      // Initialize progress for all files
      const initialProgress: DocumentUploadProgress[] = files.map(file => ({
        fileId: file.id,
        progress: 0,
        status: 'pending'
      }))
      setUploadProgress(initialProgress)

      // Upload each file using the real API
      for (const file of files) {
        try {
          // Update status to uploading
          setUploadProgress(prev => 
            prev.map(p => 
              p.fileId === file.id 
                ? { ...p, status: 'uploading' }
                : p
            )
          )

          // Create File object from DocumentFile
          const fileBlob = new File([file.file], file.name, { type: file.type })

          // Upload using DocIQ API
          const response = await dociqApi.uploadDocument(
            fileBlob,
            {
              documentType: 'financial',
              metadata: { originalId: file.id }
            },
            (progress: APIProgress) => {
              setUploadProgress(prev => 
                prev.map(p => 
                  p.fileId === file.id 
                    ? { ...p, progress: progress.percentage }
                    : p
                )
              )
            }
          )

          // Update status to processing
          setUploadProgress(prev => 
            prev.map(p => 
              p.fileId === file.id 
                ? { ...p, status: 'processing' }
                : p
            )
          )

          // Wait a moment for processing to start
          await new Promise(resolve => setTimeout(resolve, 500))

          // Update status to completed
          setUploadProgress(prev => 
            prev.map(p => 
              p.fileId === file.id 
                ? { ...p, status: 'completed' }
                : p
            )
          )

          // Add to uploaded documents
          const newDocument: DocumentMetadata = {
            id: response.documentId,
            name: file.name,
            size: file.size,
            type: file.type,
            uploadedAt: new Date().toISOString(),
            status: 'completed',
            processingLogs: [
              'Document uploaded successfully',
              'File validation completed',
              'Ready for processing'
            ]
          }

          setUploadedDocuments(prev => [...prev, newDocument])

        } catch (fileError) {
          console.error(`Upload failed for ${file.name}:`, fileError)
          
          // Mark this file as error
          setUploadProgress(prev => 
            prev.map(p => 
              p.fileId === file.id 
                ? { ...p, status: 'error', error: 'Upload failed' }
                : p
            )
          )
          
          toast.error(`Failed to upload ${file.name}`)
        }
      }

      const successfulUploads = uploadProgress.filter(p => p.status === 'completed').length
      if (successfulUploads > 0) {
        toast.success(`Successfully uploaded ${successfulUploads} document${successfulUploads > 1 ? 's' : ''}`)
      }
      
      // Clear progress after a delay
      setTimeout(() => {
        setUploadProgress([])
      }, 3000)

    } catch (error) {
      console.error('Upload process failed:', error)
      toast.error('Upload process failed. Please try again.')
      
      // Mark all as error
      setUploadProgress(prev => 
        prev.map(p => ({ 
          ...p, 
          status: 'error' as const,
          error: 'Upload process failed'
        }))
      )
    } finally {
      setIsUploading(false)
    }
  }, [])

  const removeDocument = useCallback(async (documentId: string) => {
    try {
      // Call the real API to delete the document
      await dociqApi.deleteDocument(documentId)
      setUploadedDocuments(prev => prev.filter(doc => doc.id !== documentId))
      toast.success('Document removed successfully')
    } catch (error) {
      console.error('Failed to remove document:', error)
      toast.error('Failed to remove document')
    }
  }, [])

  const refreshDocuments = useCallback(async () => {
    try {
      // Fetch documents from the API
      const response = await dociqApi.getDocuments()
      
      // Convert API response to DocumentMetadata format
      const documents: DocumentMetadata[] = response.documents.map(doc => ({
        id: doc.id,
        name: doc.fileName,
        size: doc.fileSize,
        type: doc.documentType,
        uploadedAt: doc.uploadDate,
        status: doc.status,
        processingLogs: [`Document uploaded on ${new Date(doc.uploadDate).toLocaleDateString()}`]
      }))
      
      setUploadedDocuments(documents)
      toast.success('Documents refreshed')
    } catch (error) {
      console.error('Failed to refresh documents:', error)
      toast.error('Failed to refresh documents')
    }
  }, [])

  return {
    uploadedDocuments,
    isUploading,
    uploadProgress,
    uploadDocuments,
    removeDocument,
    refreshDocuments
  }
}