/**
 * Unit tests for DocIQ™ API Service
 * Tests API integration, error handling, and data transformation
 */

import { vi, describe, it, expect, beforeEach, afterEach } from 'vitest';
import { DocIQApiService } from '../dociqApi';

// Mock axios
const mockAxios = {
  get: vi.fn(),
  post: vi.fn(),
  put: vi.fn(),
  delete: vi.fn(),
  patch: vi.fn(),
  create: vi.fn(() => mockAxios),
  defaults: {
    baseURL: '',
    headers: {}
  },
  interceptors: {
    request: { use: vi.fn() },
    response: { use: vi.fn() }
  }
};

vi.mock('axios', () => ({
  default: mockAxios,
  create: vi.fn(() => mockAxios)
}));

// Mock data
const mockDocument = {
  id: 'doc-001',
  title: 'Annual Report 2023',
  fileName: 'annual_report_2023.pdf',
  fileSize: 5242880,
  uploadDate: '2024-01-15T10:30:00Z',
  status: 'completed',
  documentType: '10-K',
  companyName: 'Test Company Inc.',
  processingProgress: 100,
  extractionConfidence: 0.92
};

const mockExtractionResult = {
  documentId: 'doc-001',
  balanceSheet: {
    totalAssets: { currentPeriod: { value: 1200000000, currency: 'USD' } },
    totalLiabilities: { currentPeriod: { value: 800000000, currency: 'USD' } },
    totalEquity: { currentPeriod: { value: 400000000, currency: 'USD' } }
  },
  incomeStatement: {
    revenue: { currentPeriod: { value: 500000000, currency: 'USD' } },
    netIncome: { currentPeriod: { value: 50000000, currency: 'USD' } }
  },
  metadata: {
    extractionTimestamp: '2024-01-15T10:35:00Z',
    confidenceScore: 0.92,
    validationPassed: true
  }
};

const mockQAAnswer = {
  questionId: 'qa-001',
  question: 'What are the total assets?',
  answer: 'The company\'s total assets are $1.2 billion as of December 31, 2023.',
  confidenceScore: 0.9,
  citations: [
    {
      documentId: 'doc-001',
      pageNumber: 45,
      section: 'Balance Sheet',
      textExcerpt: 'Total assets: $1,200,000,000'
    }
  ],
  followUpQuestions: ['How have assets changed over time?']
};

const mockJob = {
  id: 'job-001',
  documentId: 'doc-001',
  status: 'processing',
  progress: 65,
  currentStep: 'financial_extraction',
  startTime: '2024-01-15T10:30:00Z',
  estimatedCompletion: '2024-01-15T10:35:00Z'
};

describe('DocIQApiService', () => {
  let apiService: DocIQApiService;

  beforeEach(() => {
    vi.clearAllMocks();
    apiService = new DocIQApiService();
  });

  afterEach(() => {
    vi.restoreAllMocks();
  });

  describe('Document Management', () => {
    it('uploads document successfully', async () => {
      const mockFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
      const mockFormData = new FormData();
      mockFormData.append('file', mockFile);

      mockAxios.post.mockResolvedValue({
        data: {
          success: true,
          documentId: 'doc-001',
          message: 'Document uploaded successfully'
        }
      });

      const result = await apiService.uploadDocument(mockFile, {
        documentType: '10-K',
        companyName: 'Test Company'
      });

      expect(mockAxios.post).toHaveBeenCalledWith(
        '/api/dociq/documents/upload',
        expect.any(FormData),
        expect.objectContaining({
          headers: expect.objectContaining({
            'Content-Type': 'multipart/form-data'
          })
        })
      );

      expect(result).toEqual({
        success: true,
        documentId: 'doc-001',
        message: 'Document uploaded successfully'
      });
    });

    it('handles upload progress tracking', async () => {
      const mockFile = new File(['test content'], 'test.pdf', { type: 'application/pdf' });
      const mockOnProgress = vi.fn();

      mockAxios.post.mockImplementation((url, data, config) => {
        // Simulate progress callback
        if (config?.onUploadProgress) {
          config.onUploadProgress({ loaded: 50, total: 100 });
        }
        return Promise.resolve({
          data: { success: true, documentId: 'doc-001' }
        });
      });

      await apiService.uploadDocument(mockFile, {}, mockOnProgress);

      expect(mockOnProgress).toHaveBeenCalledWith({
        loaded: 50,
        total: 100,
        percentage: 50
      });
    });

    it('gets document list with filters', async () => {
      mockAxios.get.mockResolvedValue({
        data: {
          documents: [mockDocument],
          total: 1,
          page: 1,
          pageSize: 10
        }
      });

      const result = await apiService.getDocuments({
        status: 'completed',
        documentType: '10-K',
        page: 1,
        pageSize: 10
      });

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/documents', {
        params: {
          status: 'completed',
          documentType: '10-K',
          page: 1,
          pageSize: 10
        }
      });

      expect(result).toEqual({
        documents: [mockDocument],
        total: 1,
        page: 1,
        pageSize: 10
      });
    });

    it('gets single document by ID', async () => {
      mockAxios.get.mockResolvedValue({
        data: mockDocument
      });

      const result = await apiService.getDocument('doc-001');

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/documents/doc-001');
      expect(result).toEqual(mockDocument);
    });

    it('deletes document successfully', async () => {
      mockAxios.delete.mockResolvedValue({
        data: { success: true, message: 'Document deleted successfully' }
      });

      const result = await apiService.deleteDocument('doc-001');

      expect(mockAxios.delete).toHaveBeenCalledWith('/api/dociq/documents/doc-001');
      expect(result).toEqual({
        success: true,
        message: 'Document deleted successfully'
      });
    });

    it('handles bulk document operations', async () => {
      mockAxios.post.mockResolvedValue({
        data: {
          success: true,
          processed: 2,
          message: 'Bulk operation completed'
        }
      });

      const result = await apiService.bulkDocumentOperation('delete', ['doc-001', 'doc-002']);

      expect(mockAxios.post).toHaveBeenCalledWith('/api/dociq/documents/bulk', {
        action: 'delete',
        documentIds: ['doc-001', 'doc-002']
      });

      expect(result).toEqual({
        success: true,
        processed: 2,
        message: 'Bulk operation completed'
      });
    });
  });

  describe('Financial Extraction', () => {
    it('starts extraction job', async () => {
      mockAxios.post.mockResolvedValue({
        data: {
          success: true,
          jobId: 'job-001',
          message: 'Extraction job started'
        }
      });

      const result = await apiService.startExtraction('doc-001', {
        extractBalanceSheet: true,
        extractIncomeStatement: true,
        extractCashFlow: true,
        validateResults: true
      });

      expect(mockAxios.post).toHaveBeenCalledWith('/api/dociq/extraction/start', {
        documentId: 'doc-001',
        options: {
          extractBalanceSheet: true,
          extractIncomeStatement: true,
          extractCashFlow: true,
          validateResults: true
        }
      });

      expect(result).toEqual({
        success: true,
        jobId: 'job-001',
        message: 'Extraction job started'
      });
    });

    it('gets extraction results', async () => {
      mockAxios.get.mockResolvedValue({
        data: mockExtractionResult
      });

      const result = await apiService.getExtractionResults('doc-001');

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/extraction/results/doc-001');
      expect(result).toEqual(mockExtractionResult);
    });

    it('validates extraction results', async () => {
      mockAxios.post.mockResolvedValue({
        data: {
          isValid: true,
          errors: [],
          warnings: ['Minor completeness issue'],
          confidenceScore: 0.92
        }
      });

      const result = await apiService.validateExtraction('doc-001');

      expect(mockAxios.post).toHaveBeenCalledWith('/api/dociq/extraction/validate', {
        documentId: 'doc-001'
      });

      expect(result).toEqual({
        isValid: true,
        errors: [],
        warnings: ['Minor completeness issue'],
        confidenceScore: 0.92
      });
    });

    it('exports extraction results', async () => {
      const mockBlob = new Blob(['csv content'], { type: 'text/csv' });
      mockAxios.get.mockResolvedValue({
        data: mockBlob,
        headers: {
          'content-disposition': 'attachment; filename="extraction_results.csv"'
        }
      });

      const result = await apiService.exportExtractionResults('doc-001', 'csv');

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/extraction/export/doc-001', {
        params: { format: 'csv' },
        responseType: 'blob'
      });

      expect(result).toEqual({
        blob: mockBlob,
        filename: 'extraction_results.csv'
      });
    });
  });

  describe('Q&A System', () => {
    it('submits question successfully', async () => {
      mockAxios.post.mockResolvedValue({
        data: mockQAAnswer
      });

      const result = await apiService.askQuestion('What are the total assets?', ['doc-001']);

      expect(mockAxios.post).toHaveBeenCalledWith('/api/dociq/qa/ask', {
        question: 'What are the total assets?',
        documentIds: ['doc-001']
      });

      expect(result).toEqual(mockQAAnswer);
    });

    it('gets question history', async () => {
      const mockHistory = [
        {
          questionId: 'qa-001',
          question: 'What are the total assets?',
          timestamp: '2024-01-15T10:30:00Z',
          documentCount: 1
        }
      ];

      mockAxios.get.mockResolvedValue({
        data: {
          history: mockHistory,
          total: 1
        }
      });

      const result = await apiService.getQuestionHistory({
        page: 1,
        pageSize: 10
      });

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/qa/history', {
        params: { page: 1, pageSize: 10 }
      });

      expect(result).toEqual({
        history: mockHistory,
        total: 1
      });
    });

    it('rates answer', async () => {
      mockAxios.post.mockResolvedValue({
        data: { success: true, message: 'Rating submitted' }
      });

      const result = await apiService.rateAnswer('qa-001', 4, 'Good answer');

      expect(mockAxios.post).toHaveBeenCalledWith('/api/dociq/qa/rate', {
        questionId: 'qa-001',
        rating: 4,
        feedback: 'Good answer'
      });

      expect(result).toEqual({
        success: true,
        message: 'Rating submitted'
      });
    });

    it('gets question suggestions', async () => {
      const mockSuggestions = [
        'What are the total assets?',
        'What is the revenue for the latest period?'
      ];

      mockAxios.get.mockResolvedValue({
        data: { suggestions: mockSuggestions }
      });

      const result = await apiService.getQuestionSuggestions(['doc-001']);

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/qa/suggestions', {
        params: { documentIds: 'doc-001' }
      });

      expect(result).toEqual(mockSuggestions);
    });
  });

  describe('Job Management', () => {
    it('gets job status', async () => {
      mockAxios.get.mockResolvedValue({
        data: mockJob
      });

      const result = await apiService.getJobStatus('job-001');

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/jobs/job-001/status');
      expect(result).toEqual(mockJob);
    });

    it('cancels job', async () => {
      mockAxios.post.mockResolvedValue({
        data: { success: true, message: 'Job cancelled' }
      });

      const result = await apiService.cancelJob('job-001');

      expect(mockAxios.post).toHaveBeenCalledWith('/api/dociq/jobs/job-001/cancel');
      expect(result).toEqual({
        success: true,
        message: 'Job cancelled'
      });
    });

    it('retries failed job', async () => {
      mockAxios.post.mockResolvedValue({
        data: {
          success: true,
          newJobId: 'job-002',
          message: 'Job restarted'
        }
      });

      const result = await apiService.retryJob('job-001');

      expect(mockAxios.post).toHaveBeenCalledWith('/api/dociq/jobs/job-001/retry');
      expect(result).toEqual({
        success: true,
        newJobId: 'job-002',
        message: 'Job restarted'
      });
    });

    it('gets job list with filters', async () => {
      mockAxios.get.mockResolvedValue({
        data: {
          jobs: [mockJob],
          total: 1
        }
      });

      const result = await apiService.getJobs({
        status: 'processing',
        page: 1,
        pageSize: 10
      });

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/jobs', {
        params: {
          status: 'processing',
          page: 1,
          pageSize: 10
        }
      });

      expect(result).toEqual({
        jobs: [mockJob],
        total: 1
      });
    });
  });

  describe('Change Detection', () => {
    it('compares documents', async () => {
      const mockComparison = {
        documentIds: ['doc-001', 'doc-002'],
        changes: [
          {
            field: 'totalAssets',
            oldValue: 1000000000,
            newValue: 1200000000,
            changePercent: 20,
            significance: 'high'
          }
        ],
        summary: {
          totalChanges: 1,
          significantChanges: 1
        }
      };

      mockAxios.post.mockResolvedValue({
        data: mockComparison
      });

      const result = await apiService.compareDocuments(['doc-001', 'doc-002']);

      expect(mockAxios.post).toHaveBeenCalledWith('/api/dociq/comparison/compare', {
        documentIds: ['doc-001', 'doc-002']
      });

      expect(result).toEqual(mockComparison);
    });

    it('gets comparison history', async () => {
      const mockHistory = [
        {
          id: 'comp-001',
          documentIds: ['doc-001', 'doc-002'],
          timestamp: '2024-01-15T10:30:00Z',
          changesCount: 5
        }
      ];

      mockAxios.get.mockResolvedValue({
        data: { comparisons: mockHistory }
      });

      const result = await apiService.getComparisonHistory();

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/comparison/history');
      expect(result).toEqual(mockHistory);
    });
  });

  describe('Settings Management', () => {
    it('gets DocIQ settings', async () => {
      const mockSettings = {
        llm: {
          provider: 'openai',
          model: 'gpt-4',
          temperature: 0.0
        },
        processing: {
          maxConcurrentJobs: 5,
          extractionTimeout: 300
        }
      };

      mockAxios.get.mockResolvedValue({
        data: { settings: mockSettings }
      });

      const result = await apiService.getSettings();

      expect(mockAxios.get).toHaveBeenCalledWith('/api/dociq/settings');
      expect(result).toEqual(mockSettings);
    });

    it('updates DocIQ settings', async () => {
      const newSettings = {
        llm: {
          provider: 'anthropic',
          model: 'claude-3-sonnet',
          temperature: 0.1
        }
      };

      mockAxios.put.mockResolvedValue({
        data: {
          success: true,
          settings: newSettings,
          message: 'Settings updated'
        }
      });

      const result = await apiService.updateSettings(newSettings);

      expect(mockAxios.put).toHaveBeenCalledWith('/api/dociq/settings', {
        settings: newSettings
      });

      expect(result).toEqual({
        success: true,
        settings: newSettings,
        message: 'Settings updated'
      });
    });
  });

  describe('Error Handling', () => {
    it('handles network errors', async () => {
      mockAxios.get.mockRejectedValue(new Error('Network Error'));

      await expect(apiService.getDocuments()).rejects.toThrow('Network Error');
    });

    it('handles API errors with error response', async () => {
      const errorResponse = {
        response: {
          status: 400,
          data: {
            error: 'Invalid request',
            message: 'Document ID is required'
          }
        }
      };

      mockAxios.get.mockRejectedValue(errorResponse);

      await expect(apiService.getDocument('invalid-id')).rejects.toMatchObject({
        response: {
          status: 400,
          data: {
            error: 'Invalid request',
            message: 'Document ID is required'
          }
        }
      });
    });

    it('handles timeout errors', async () => {
      const timeoutError = {
        code: 'ECONNABORTED',
        message: 'timeout of 5000ms exceeded'
      };

      mockAxios.post.mockRejectedValue(timeoutError);

      await expect(apiService.startExtraction('doc-001')).rejects.toMatchObject({
        code: 'ECONNABORTED',
        message: 'timeout of 5000ms exceeded'
      });
    });

    it('handles 401 unauthorized errors', async () => {
      const unauthorizedError = {
        response: {
          status: 401,
          data: { error: 'Unauthorized' }
        }
      };

      mockAxios.get.mockRejectedValue(unauthorizedError);

      await expect(apiService.getDocuments()).rejects.toMatchObject({
        response: {
          status: 401,
          data: { error: 'Unauthorized' }
        }
      });
    });

    it('handles 500 server errors', async () => {
      const serverError = {
        response: {
          status: 500,
          data: { error: 'Internal Server Error' }
        }
      };

      mockAxios.get.mockRejectedValue(serverError);

      await expect(apiService.getDocuments()).rejects.toMatchObject({
        response: {
          status: 500,
          data: { error: 'Internal Server Error' }
        }
      });
    });
  });

  describe('Request Interceptors', () => {
    it('adds authentication headers', () => {
      // Verify that request interceptor is set up
      expect(mockAxios.interceptors.request.use).toHaveBeenCalled();
    });

    it('handles response transformation', () => {
      // Verify that response interceptor is set up
      expect(mockAxios.interceptors.response.use).toHaveBeenCalled();
    });
  });

  describe('WebSocket Integration', () => {
    it('establishes WebSocket connection for real-time updates', () => {
      const mockWebSocket = {
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
        close: vi.fn()
      };

      global.WebSocket = vi.fn(() => mockWebSocket) as any;

      const onUpdate = vi.fn();
      const connection = apiService.subscribeToUpdates(['doc-001'], onUpdate);

      expect(global.WebSocket).toHaveBeenCalledWith(
        expect.stringContaining('/api/dociq/ws')
      );

      // Cleanup
      connection.close();
      expect(mockWebSocket.close).toHaveBeenCalled();
    });
  });
});