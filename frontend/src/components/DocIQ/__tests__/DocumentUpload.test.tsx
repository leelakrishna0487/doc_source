/**
 * Unit tests for DocIQ™ Document Upload Component
 * Tests drag-and-drop functionality, file validation, and shadcn/ui integration
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';

import { DocumentUpload } from '../DocumentUpload';

// Mock file objects
const createMockFile = (name: string, size: number, type: string) => {
  const file = new File(['mock content'], name, { type });
  Object.defineProperty(file, 'size', { value: size });
  return file;
};

const mockValidFiles = [
  createMockFile('annual_report_2023.pdf', 5 * 1024 * 1024, 'application/pdf'),
  createMockFile('quarterly_report_q1.pdf', 3 * 1024 * 1024, 'application/pdf'),
  createMockFile('financial_statements.docx', 2 * 1024 * 1024, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
];

const mockInvalidFiles = [
  createMockFile('image.jpg', 1 * 1024 * 1024, 'image/jpeg'),
  createMockFile('large_file.pdf', 200 * 1024 * 1024, 'application/pdf'), // Too large
  createMockFile('document.txt', 1024, 'text/plain')
];

describe('DocumentUpload', () => {
  const mockOnFilesSelected = vi.fn();
  const mockOnUploadProgress = vi.fn();
  const mockOnUploadComplete = vi.fn();
  const mockOnUploadError = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders upload area with correct initial state', () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        maxFileSize={100 * 1024 * 1024} // 100MB
        acceptedFileTypes={['.pdf', '.docx', '.doc']}
      />
    );

    expect(screen.getByText('Upload Financial Documents')).toBeInTheDocument();
    expect(screen.getByText('Drag and drop files here, or click to browse')).toBeInTheDocument();
    expect(screen.getByText('Supported formats: PDF, DOCX, DOC')).toBeInTheDocument();
    expect(screen.getByText('Maximum file size: 100 MB')).toBeInTheDocument();
  });

  it('shows drag-over state when files are dragged over', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.dragEnter(dropZone, {
      dataTransfer: {
        files: mockValidFiles,
        types: ['Files']
      }
    });

    expect(dropZone).toHaveClass('border-primary');
    expect(screen.getByText('Drop files here')).toBeInTheDocument();
  });

  it('handles file drop correctly', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: mockValidFiles
      }
    });

    await waitFor(() => {
      expect(mockOnFilesSelected).toHaveBeenCalledWith(mockValidFiles);
    });
  });

  it('handles file selection through file input', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
      />
    );

    const fileInput = screen.getByTestId('file-input');
    
    await user.upload(fileInput, mockValidFiles);

    expect(mockOnFilesSelected).toHaveBeenCalledWith(mockValidFiles);
  });

  it('validates file types correctly', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        acceptedFileTypes={['.pdf', '.docx']}
        onUploadError={mockOnUploadError}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: [mockInvalidFiles[0]] // JPEG file
      }
    });

    await waitFor(() => {
      expect(mockOnUploadError).toHaveBeenCalledWith(
        expect.objectContaining({
          type: 'invalid_file_type',
          message: expect.stringContaining('not supported')
        })
      );
    });
  });

  it('validates file size correctly', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        maxFileSize={10 * 1024 * 1024} // 10MB
        onUploadError={mockOnUploadError}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: [mockInvalidFiles[1]] // Large file
      }
    });

    await waitFor(() => {
      expect(mockOnUploadError).toHaveBeenCalledWith(
        expect.objectContaining({
          type: 'file_too_large',
          message: expect.stringContaining('exceeds maximum size')
        })
      );
    });
  });

  it('shows file preview after selection', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        showPreview={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: mockValidFiles
      }
    });

    await waitFor(() => {
      expect(screen.getByText('annual_report_2023.pdf')).toBeInTheDocument();
      expect(screen.getByText('quarterly_report_q1.pdf')).toBeInTheDocument();
      expect(screen.getByText('financial_statements.docx')).toBeInTheDocument();
    });

    // Check file sizes are displayed
    expect(screen.getByText('5.0 MB')).toBeInTheDocument();
    expect(screen.getByText('3.0 MB')).toBeInTheDocument();
    expect(screen.getByText('2.0 MB')).toBeInTheDocument();
  });

  it('allows removing files from preview', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        showPreview={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: mockValidFiles
      }
    });

    await waitFor(() => {
      expect(screen.getByText('annual_report_2023.pdf')).toBeInTheDocument();
    });

    // Find and click remove button for first file
    const removeButtons = screen.getAllByRole('button', { name: /remove/i });
    await user.click(removeButtons[0]);

    expect(screen.queryByText('annual_report_2023.pdf')).not.toBeInTheDocument();
    expect(screen.getByText('quarterly_report_q1.pdf')).toBeInTheDocument();
  });

  it('shows upload progress when uploading', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        onUploadProgress={mockOnUploadProgress}
        showProgress={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: [mockValidFiles[0]]
      }
    });

    // Simulate upload progress
    await waitFor(() => {
      mockOnUploadProgress({ fileName: 'annual_report_2023.pdf', progress: 50 });
    });

    expect(screen.getByText('Uploading...')).toBeInTheDocument();
    expect(screen.getByRole('progressbar')).toBeInTheDocument();
  });

  it('shows success state after upload completion', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        onUploadComplete={mockOnUploadComplete}
        showProgress={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: [mockValidFiles[0]]
      }
    });

    // Simulate upload completion
    await waitFor(() => {
      mockOnUploadComplete({
        fileName: 'annual_report_2023.pdf',
        documentId: 'doc-123',
        success: true
      });
    });

    expect(screen.getByText('Upload Complete')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /upload more/i })).toBeInTheDocument();
  });

  it('shows error state when upload fails', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        onUploadError={mockOnUploadError}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: [mockValidFiles[0]]
      }
    });

    // Simulate upload error
    await waitFor(() => {
      mockOnUploadError({
        type: 'upload_failed',
        message: 'Network error occurred',
        fileName: 'annual_report_2023.pdf'
      });
    });

    expect(screen.getByText('Upload Failed')).toBeInTheDocument();
    expect(screen.getByText('Network error occurred')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument();
  });

  it('supports multiple file selection', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        multiple={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: mockValidFiles
      }
    });

    await waitFor(() => {
      expect(mockOnFilesSelected).toHaveBeenCalledWith(mockValidFiles);
    });
  });

  it('restricts to single file when multiple is false', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        multiple={false}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: mockValidFiles
      }
    });

    await waitFor(() => {
      expect(mockOnFilesSelected).toHaveBeenCalledWith([mockValidFiles[0]]);
    });
  });

  it('shows document type detection', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        showPreview={true}
        detectDocumentType={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: [mockValidFiles[0]]
      }
    });

    await waitFor(() => {
      expect(screen.getByText('annual_report_2023.pdf')).toBeInTheDocument();
      expect(screen.getByText('Detected: Annual Report')).toBeInTheDocument();
    });
  });

  it('handles paste events for file upload', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        supportPaste={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.paste(dropZone, {
      clipboardData: {
        files: [mockValidFiles[0]]
      }
    });

    await waitFor(() => {
      expect(mockOnFilesSelected).toHaveBeenCalledWith([mockValidFiles[0]]);
    });
  });

  it('shows upload statistics', async () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        showPreview={true}
        showStats={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: mockValidFiles
      }
    });

    await waitFor(() => {
      expect(screen.getByText('3 files selected')).toBeInTheDocument();
      expect(screen.getByText('Total size: 10.0 MB')).toBeInTheDocument();
    });
  });

  it('supports custom validation rules', async () => {
    const customValidator = vi.fn().mockReturnValue({
      isValid: false,
      error: 'Custom validation failed'
    });

    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        customValidator={customValidator}
        onUploadError={mockOnUploadError}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    fireEvent.drop(dropZone, {
      dataTransfer: {
        files: [mockValidFiles[0]]
      }
    });

    await waitFor(() => {
      expect(customValidator).toHaveBeenCalledWith(mockValidFiles[0]);
      expect(mockOnUploadError).toHaveBeenCalledWith(
        expect.objectContaining({
          type: 'custom_validation_failed',
          message: 'Custom validation failed'
        })
      );
    });
  });

  it('handles keyboard navigation', async () => {
    const user = userEvent.setup();
    
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    
    // Focus the drop zone
    await user.tab();
    expect(dropZone).toHaveFocus();

    // Press Enter to trigger file selection
    await user.keyboard('{Enter}');
    
    // File input should be triggered (we can't easily test this without mocking)
    expect(dropZone).toHaveAttribute('tabIndex', '0');
  });

  it('shows accessibility labels correctly', () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        ariaLabel="Upload financial documents"
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    expect(dropZone).toHaveAttribute('aria-label', 'Upload financial documents');
    expect(dropZone).toHaveAttribute('role', 'button');
  });

  it('handles disabled state', () => {
    render(
      <DocumentUpload
        onFilesSelected={mockOnFilesSelected}
        disabled={true}
      />
    );

    const dropZone = screen.getByTestId('document-upload-dropzone');
    expect(dropZone).toHaveClass('opacity-50');
    expect(dropZone).toHaveAttribute('aria-disabled', 'true');
    expect(screen.getByText('Upload is currently disabled')).toBeInTheDocument();
  });
});