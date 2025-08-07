/**
 * DocIQ™ API Service
 * Handles all API calls related to DocIQ™ functionality
 */

import { apiClient } from '../lib/axios';

export interface DocumentUploadOptions {
  documentType?: string;
  companyName?: string;
  metadata?: Record<string, any>;
}

export interface DocumentUploadProgress {
  loaded: number;
  total: number;
  percentage: number;
}

export interface DocumentUploadResponse {
  success: boolean;
  documentId: string;
  message: string;
}

export interface Document {
  id: string;
  title: string;
  fileName: string;
  fileSize: number;
  uploadDate: string;
  status: string;
  documentType: string;
  companyName: string;
  processingProgress: number;
  extractionConfidence: number;
}

export interface DocumentListResponse {
  documents: Document[];
  total: number;
  page: number;
  pageSize: number;
}

export interface ExtractionOptions {
  extractBalanceSheet?: boolean;
  extractIncomeStatement?: boolean;
  extractCashFlow?: boolean;
  validateResults?: boolean;
}

export interface ExtractionResult {
  documentId: string;
  balanceSheet?: any;
  incomeStatement?: any;
  cashFlow?: any;
  metadata: {
    extractionTimestamp: string;
    confidenceScore: number;
    validationPassed: boolean;
  };
}

export interface QAAnswer {
  questionId: string;
  question: string;
  answer: string;
  confidenceScore: number;
  citations: Array<{
    documentId: string;
    pageNumber: number;
    section: string;
    textExcerpt: string;
  }>;
  followUpQuestions: string[];
}

export interface Job {
  id: string;
  documentId: string;
  status: string;
  progress: number;
  currentStep: string;
  startTime: string;
  estimatedCompletion?: string;
}

export class DocIQApiService {
  private baseURL = '/api/dociq';

  // Document Management
  async uploadDocument(
    file: File, 
    options: DocumentUploadOptions = {},
    onProgress?: (progress: DocumentUploadProgress) => void
  ): Promise<DocumentUploadResponse> {
    const formData = new FormData();
    formData.append('file', file);
    
    if (options.documentType) {
      formData.append('document_type', options.documentType);
    }
    
    if (options.metadata) {
      formData.append('metadata', JSON.stringify(options.metadata));
    }

    const response = await apiClient.post(
      `${this.baseURL}/documents/upload`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (onProgress && progressEvent.total) {
            const percentage = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            onProgress({
              loaded: progressEvent.loaded,
              total: progressEvent.total,
              percentage
            });
          }
        }
      }
    );

    return {
      success: true,
      documentId: response.data.document_id,
      message: response.data.message
    };
  }

  async getDocuments(filters: {
    status?: string;
    documentType?: string;
    page?: number;
    pageSize?: number;
  } = {}): Promise<DocumentListResponse> {
    const response = await apiClient.get(`${this.baseURL}/documents`, {
      params: filters
    });

    return response.data;
  }

  async getDocument(documentId: string): Promise<Document> {
    const response = await apiClient.get(`${this.baseURL}/documents/${documentId}`);
    return response.data;
  }

  async deleteDocument(documentId: string): Promise<{ success: boolean; message: string }> {
    const response = await apiClient.delete(`${this.baseURL}/documents/${documentId}`);
    return response.data;
  }

  async bulkDocumentOperation(
    action: string, 
    documentIds: string[]
  ): Promise<{ success: boolean; processed: number; message: string }> {
    const response = await apiClient.post(`${this.baseURL}/documents/bulk`, {
      action,
      documentIds
    });
    return response.data;
  }

  // Financial Extraction
  async startExtraction(
    documentId: string, 
    options: ExtractionOptions = {}
  ): Promise<{ success: boolean; jobId: string; message: string }> {
    const response = await apiClient.post(`${this.baseURL}/extraction/start`, {
      documentId,
      options
    });
    return response.data;
  }

  async getExtractionResults(documentId: string): Promise<ExtractionResult> {
    const response = await apiClient.get(`${this.baseURL}/extraction/results/${documentId}`);
    return response.data;
  }

  async validateExtraction(documentId: string): Promise<{
    isValid: boolean;
    errors: string[];
    warnings: string[];
    confidenceScore: number;
  }> {
    const response = await apiClient.post(`${this.baseURL}/extraction/validate`, {
      documentId
    });
    return response.data;
  }

  async exportExtractionResults(
    documentId: string, 
    format: string
  ): Promise<{ blob: Blob; filename: string }> {
    const response = await apiClient.get(`${this.baseURL}/extraction/export/${documentId}`, {
      params: { format },
      responseType: 'blob'
    });

    const filename = response.headers['content-disposition']
      ?.split('filename=')[1]
      ?.replace(/"/g, '') || `extraction_results.${format}`;

    return {
      blob: response.data,
      filename
    };
  }

  // Q&A System
  async askQuestion(question: string, documentIds: string[]): Promise<QAAnswer> {
    const response = await apiClient.post(`${this.baseURL}/qa/ask`, {
      question,
      documentIds
    });
    return response.data;
  }

  async getQuestionHistory(filters: {
    page?: number;
    pageSize?: number;
  } = {}): Promise<{ history: any[]; total: number }> {
    const response = await apiClient.get(`${this.baseURL}/qa/history`, {
      params: filters
    });
    return response.data;
  }

  async rateAnswer(
    questionId: string, 
    rating: number, 
    feedback?: string
  ): Promise<{ success: boolean; message: string }> {
    const response = await apiClient.post(`${this.baseURL}/qa/rate`, {
      questionId,
      rating,
      feedback
    });
    return response.data;
  }

  async getQuestionSuggestions(documentIds: string[]): Promise<string[]> {
    const response = await apiClient.get(`${this.baseURL}/qa/suggestions`, {
      params: { documentIds: documentIds.join(',') }
    });
    return response.data.suggestions;
  }

  // Job Management
  async getJobStatus(jobId: string): Promise<Job> {
    const response = await apiClient.get(`${this.baseURL}/workflow/jobs/${jobId}`);
    return response.data.job_summary;
  }

  async cancelJob(jobId: string): Promise<{ success: boolean; message: string }> {
    const response = await apiClient.post(`${this.baseURL}/workflow/jobs/${jobId}/cancel`);
    return response.data;
  }

  async retryJob(jobId: string): Promise<{ 
    success: boolean; 
    newJobId: string; 
    message: string 
  }> {
    const response = await apiClient.post(`${this.baseURL}/workflow/jobs/${jobId}/retry`);
    return response.data;
  }

  async getJobs(filters: {
    status?: string;
    page?: number;
    pageSize?: number;
  } = {}): Promise<{ jobs: Job[]; total: number }> {
    const response = await apiClient.get(`${this.baseURL}/workflow/jobs`, {
      params: filters
    });
    return response.data;
  }

  // Change Detection
  async compareDocuments(documentIds: string[]): Promise<any> {
    const response = await apiClient.post(`${this.baseURL}/comparison/compare`, {
      documentIds
    });
    return response.data;
  }

  async getComparisonHistory(): Promise<any[]> {
    const response = await apiClient.get(`${this.baseURL}/comparison/history`);
    return response.data.comparisons;
  }

  // Settings Management
  async getSettings(): Promise<any> {
    const response = await apiClient.get(`${this.baseURL}/settings`);
    return response.data.settings || response.data;
  }

  async updateSettings(settings: any): Promise<{
    success: boolean;
    settings: any;
    message: string;
  }> {
    const response = await apiClient.put(`${this.baseURL}/settings`, {
      settings
    });
    return response.data;
  }

  // WebSocket Integration
  subscribeToUpdates(
    documentIds: string[], 
    onUpdate: (update: any) => void
  ): { close: () => void } {
    const wsUrl = `${window.location.protocol === 'https:' ? 'wss:' : 'ws:'}//${window.location.host}/api/dociq/ws`;
    const ws = new WebSocket(wsUrl);

    ws.addEventListener('open', () => {
      ws.send(JSON.stringify({
        type: 'subscribe',
        documentIds
      }));
    });

    ws.addEventListener('message', (event) => {
      const update = JSON.parse(event.data);
      onUpdate(update);
    });

    return {
      close: () => ws.close()
    };
  }
}

// Export singleton instance
export const dociqApi = new DocIQApiService();

// Export individual methods for convenience
export const {
  uploadDocument,
  getDocuments,
  getDocument,
  deleteDocument,
  bulkDocumentOperation,
  startExtraction,
  getExtractionResults,
  validateExtraction,
  exportExtractionResults,
  askQuestion,
  getQuestionHistory,
  rateAnswer,
  getQuestionSuggestions,
  getJobStatus,
  cancelJob,
  retryJob,
  getJobs,
  compareDocuments,
  getComparisonHistory,
  getSettings,
  updateSettings
} = dociqApi;