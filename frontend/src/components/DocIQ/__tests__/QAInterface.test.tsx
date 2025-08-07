/**
 * Unit tests for DocIQ™ Q&A Interface Components
 */

import React from 'react';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { vi } from 'vitest';

import { QAInterface } from '../QAInterface';
import { QuestionInput } from '../QuestionInput';
import { AnswerDisplay } from '../AnswerDisplay';
import { QuestionHistory } from '../QuestionHistory';

// Mock data
const mockQAAnswer = {
  question_id: 'test-id-1',
  question: 'What are the total assets?',
  answer: 'The company\'s total assets are $1.2 billion as of December 31, 2023.',
  confidence_score: 0.9,
  completeness_score: 0.85,
  relevance_score: 0.92,
  citations: [
    {
      document_id: 'doc-001',
      document_title: 'Annual Report 2023',
      page_number: 45,
      section: 'Balance Sheet',
      text_excerpt: 'Total assets: $1,200,000,000',
      confidence_score: 0.95
    }
  ],
  source_documents: ['doc-001'],
  primary_sources: ['doc-001'],
  limitations: ['Data is as of December 31, 2023'],
  assumptions: ['Assumes US GAAP accounting standards'],
  follow_up_questions: ['How have assets changed over time?', 'What are the main asset categories?'],
  related_topics: ['Balance Sheet', 'Financial Position'],
  suggested_analysis: ['Asset composition analysis', 'Year-over-year comparison'],
  timestamp: '2024-01-15T10:30:00Z',
  model_used: 'gpt-4',
  processing_time_seconds: 2.5,
  retrieval_method: 'vector_search'
};

const mockHistoryItems = [
  {
    question_id: 'hist-1',
    question: 'What is the revenue?',
    answer: 'Revenue was $500 million.',
    confidence_score: 0.8,
    timestamp: '2024-01-15T09:00:00Z',
    document_count: 2,
    category: 'income_statement'
  },
  {
    question_id: 'hist-2',
    question: 'What are the cash flows?',
    answer: 'Operating cash flow was $100 million.',
    confidence_score: 0.75,
    timestamp: '2024-01-15T08:00:00Z',
    bookmarked: true,
    document_count: 1,
    category: 'cash_flow'
  }
];

const mockSuggestions = [
  {
    text: 'What are the total assets?',
    category: 'balance_sheet',
    confidence: 0.9
  },
  {
    text: 'What is the revenue for the latest period?',
    category: 'income_statement',
    confidence: 0.85
  }
];

describe('QAInterface', () => {
  const mockOnQuestionSubmit = vi.fn();
  const mockOnRateAnswer = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders the Q&A interface correctly', () => {
    render(
      <QAInterface
        documentIds={['doc-001']}
        onQuestionSubmit={mockOnQuestionSubmit}
        onRateAnswer={mockOnRateAnswer}
      />
    );

    expect(screen.getByText('Financial Document Q&A')).toBeInTheDocument();
    expect(screen.getByText('Searching across 1 document')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Ask a question about your financial documents...')).toBeInTheDocument();
  });

  it('shows empty state when no questions asked', () => {
    render(<QAInterface />);

    expect(screen.getByText('Ask a question about your financial documents')).toBeInTheDocument();
    expect(screen.getByText('I can help you find specific information, analyze trends, and explain financial data.')).toBeInTheDocument();
  });

  it('submits question when Enter is pressed', async () => {
    const user = userEvent.setup();
    mockOnQuestionSubmit.mockResolvedValue(mockQAAnswer);

    render(
      <QAInterface
        onQuestionSubmit={mockOnQuestionSubmit}
      />
    );

    const textarea = screen.getByPlaceholderText('Ask a question about your financial documents...');
    await user.type(textarea, 'What are the total assets?');
    await user.keyboard('{Enter}');

    expect(mockOnQuestionSubmit).toHaveBeenCalledWith('What are the total assets?');
  });

  it('submits question when send button is clicked', async () => {
    const user = userEvent.setup();
    mockOnQuestionSubmit.mockResolvedValue(mockQAAnswer);

    render(
      <QAInterface
        onQuestionSubmit={mockOnQuestionSubmit}
      />
    );

    const textarea = screen.getByPlaceholderText('Ask a question about your financial documents...');
    const sendButton = screen.getByRole('button');

    await user.type(textarea, 'What are the total assets?');
    await user.click(sendButton);

    expect(mockOnQuestionSubmit).toHaveBeenCalledWith('What are the total assets?');
  });

  it('shows loading state during question processing', async () => {
    const user = userEvent.setup();
    let resolvePromise: (value: any) => void;
    const promise = new Promise(resolve => {
      resolvePromise = resolve;
    });
    mockOnQuestionSubmit.mockReturnValue(promise);

    render(
      <QAInterface
        onQuestionSubmit={mockOnQuestionSubmit}
      />
    );

    const textarea = screen.getByPlaceholderText('Ask a question about your financial documents...');
    await user.type(textarea, 'Test question');
    await user.keyboard('{Enter}');

    expect(screen.getByText('Analyzing documents...')).toBeInTheDocument();

    // Resolve the promise
    resolvePromise!(mockQAAnswer);
    await waitFor(() => {
      expect(screen.queryByText('Analyzing documents...')).not.toBeInTheDocument();
    });
  });

  it('displays answer after question is submitted', async () => {
    const user = userEvent.setup();
    mockOnQuestionSubmit.mockResolvedValue(mockQAAnswer);

    render(
      <QAInterface
        onQuestionSubmit={mockOnQuestionSubmit}
      />
    );

    const textarea = screen.getByPlaceholderText('Ask a question about your financial documents...');
    await user.type(textarea, 'What are the total assets?');
    await user.keyboard('{Enter}');

    await waitFor(() => {
      expect(screen.getByText('What are the total assets?')).toBeInTheDocument();
      expect(screen.getByText('The company\'s total assets are $1.2 billion as of December 31, 2023.')).toBeInTheDocument();
    });
  });

  it('shows follow-up questions', async () => {
    const user = userEvent.setup();
    mockOnQuestionSubmit.mockResolvedValue(mockQAAnswer);

    render(
      <QAInterface
        onQuestionSubmit={mockOnQuestionSubmit}
      />
    );

    const textarea = screen.getByPlaceholderText('Ask a question about your financial documents...');
    await user.type(textarea, 'What are the total assets?');
    await user.keyboard('{Enter}');

    await waitFor(() => {
      expect(screen.getByText('How have assets changed over time?')).toBeInTheDocument();
      expect(screen.getByText('What are the main asset categories?')).toBeInTheDocument();
    });
  });

  it('handles rating answers', async () => {
    const user = userEvent.setup();
    mockOnQuestionSubmit.mockResolvedValue(mockQAAnswer);

    render(
      <QAInterface
        onQuestionSubmit={mockOnQuestionSubmit}
        onRateAnswer={mockOnRateAnswer}
      />
    );

    // Submit question first
    const textarea = screen.getByPlaceholderText('Ask a question about your financial documents...');
    await user.type(textarea, 'What are the total assets?');
    await user.keyboard('{Enter}');

    await waitFor(() => {
      expect(screen.getByText('What are the total assets?')).toBeInTheDocument();
    });

    // Rate the answer
    const thumbsUpButton = screen.getByRole('button', { name: /thumbs up/i });
    await user.click(thumbsUpButton);

    expect(mockOnRateAnswer).toHaveBeenCalledWith('test-id-1', 5);
  });
});

describe('QuestionInput', () => {
  const mockOnChange = vi.fn();
  const mockOnSubmit = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders input with placeholder', () => {
    render(
      <QuestionInput
        value=""
        onChange={mockOnChange}
        onSubmit={mockOnSubmit}
        placeholder="Test placeholder"
      />
    );

    expect(screen.getByPlaceholderText('Test placeholder')).toBeInTheDocument();
  });

  it('calls onChange when text is typed', async () => {
    const user = userEvent.setup();

    render(
      <QuestionInput
        value=""
        onChange={mockOnChange}
        onSubmit={mockOnSubmit}
      />
    );

    const textarea = screen.getByRole('textbox');
    await user.type(textarea, 'Test question');

    expect(mockOnChange).toHaveBeenCalledTimes(13); // One for each character
  });

  it('shows suggestions when typing', async () => {
    const user = userEvent.setup();

    render(
      <QuestionInput
        value="assets"
        onChange={mockOnChange}
        onSubmit={mockOnSubmit}
        suggestions={mockSuggestions}
      />
    );

    const textarea = screen.getByRole('textbox');
    await user.click(textarea);

    expect(screen.getByText('What are the total assets?')).toBeInTheDocument();
  });

  it('submits on Enter key', async () => {
    const user = userEvent.setup();

    render(
      <QuestionInput
        value="Test question"
        onChange={mockOnChange}
        onSubmit={mockOnSubmit}
      />
    );

    const textarea = screen.getByRole('textbox');
    await user.click(textarea);
    await user.keyboard('{Enter}');

    expect(mockOnSubmit).toHaveBeenCalledWith('Test question');
  });

  it('shows character count', () => {
    render(
      <QuestionInput
        value="Test question"
        onChange={mockOnChange}
        onSubmit={mockOnSubmit}
        maxLength={100}
      />
    );

    expect(screen.getByText('13/100')).toBeInTheDocument();
  });

  it('disables submit when over character limit', () => {
    render(
      <QuestionInput
        value="This is a very long question that exceeds the limit"
        onChange={mockOnChange}
        onSubmit={mockOnSubmit}
        maxLength={20}
      />
    );

    const sendButton = screen.getByRole('button');
    expect(sendButton).toBeDisabled();
  });
});

describe('AnswerDisplay', () => {
  const mockOnRate = vi.fn();
  const mockOnCopy = vi.fn();
  const mockOnCitationClick = vi.fn();
  const mockOnFollowUpClick = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders answer with question and response', () => {
    render(
      <AnswerDisplay
        answer={mockQAAnswer}
        onRate={mockOnRate}
        onCopy={mockOnCopy}
      />
    );

    expect(screen.getByText('What are the total assets?')).toBeInTheDocument();
    expect(screen.getByText('The company\'s total assets are $1.2 billion as of December 31, 2023.')).toBeInTheDocument();
  });

  it('shows confidence score with correct styling', () => {
    render(
      <AnswerDisplay
        answer={mockQAAnswer}
      />
    );

    expect(screen.getByText('High Confidence (90%)')).toBeInTheDocument();
  });

  it('displays citations correctly', () => {
    render(
      <AnswerDisplay
        answer={mockQAAnswer}
        onCitationClick={mockOnCitationClick}
      />
    );

    expect(screen.getByText('Sources (1)')).toBeInTheDocument();
    expect(screen.getByText('Annual Report 2023')).toBeInTheDocument();
    expect(screen.getByText('Page 45')).toBeInTheDocument();
    expect(screen.getByText('Balance Sheet')).toBeInTheDocument();
  });

  it('shows quality metrics when available', () => {
    render(
      <AnswerDisplay
        answer={mockQAAnswer}
      />
    );

    expect(screen.getByText('Answer Quality')).toBeInTheDocument();
    expect(screen.getByText('Completeness')).toBeInTheDocument();
    expect(screen.getByText('Relevance')).toBeInTheDocument();
  });

  it('displays limitations when present', () => {
    render(
      <AnswerDisplay
        answer={mockQAAnswer}
      />
    );

    expect(screen.getByText('Limitations (1)')).toBeInTheDocument();
  });

  it('shows follow-up questions', () => {
    render(
      <AnswerDisplay
        answer={mockQAAnswer}
        onFollowUpClick={mockOnFollowUpClick}
      />
    );

    expect(screen.getByText('Related Questions')).toBeInTheDocument();
    expect(screen.getByText('How have assets changed over time?')).toBeInTheDocument();
  });

  it('handles rating clicks', async () => {
    const user = userEvent.setup();

    render(
      <AnswerDisplay
        answer={mockQAAnswer}
        onRate={mockOnRate}
      />
    );

    const starButtons = screen.getAllByRole('button').filter(button => 
      button.querySelector('svg')?.classList.contains('h-3')
    );
    
    // Click the 4th star (rating 4)
    await user.click(starButtons[3]);

    expect(mockOnRate).toHaveBeenCalledWith('test-id-1', 4, undefined);
  });

  it('handles copy functionality', async () => {
    const user = userEvent.setup();

    render(
      <AnswerDisplay
        answer={mockQAAnswer}
        onCopy={mockOnCopy}
      />
    );

    const copyButton = screen.getByRole('button', { name: /copy/i });
    await user.click(copyButton);

    expect(mockOnCopy).toHaveBeenCalled();
  });
});

describe('QuestionHistory', () => {
  const mockOnQuestionSelect = vi.fn();
  const mockOnQuestionRerun = vi.fn();
  const mockOnBookmarkToggle = vi.fn();
  const mockOnDeleteQuestion = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('renders history with correct stats', () => {
    render(
      <QuestionHistory
        history={mockHistoryItems}
        onQuestionSelect={mockOnQuestionSelect}
      />
    );

    expect(screen.getByText('Question History')).toBeInTheDocument();
    expect(screen.getByText('2')).toBeInTheDocument(); // Total count
    expect(screen.getByText('1 bookmarked')).toBeInTheDocument();
  });

  it('displays history items correctly', () => {
    render(
      <QuestionHistory
        history={mockHistoryItems}
        onQuestionSelect={mockOnQuestionSelect}
      />
    );

    expect(screen.getByText('What is the revenue?')).toBeInTheDocument();
    expect(screen.getByText('What are the cash flows?')).toBeInTheDocument();
  });

  it('filters history by search query', async () => {
    const user = userEvent.setup();

    render(
      <QuestionHistory
        history={mockHistoryItems}
        onQuestionSelect={mockOnQuestionSelect}
      />
    );

    const searchInput = screen.getByPlaceholderText('Search questions and answers...');
    await user.type(searchInput, 'revenue');

    expect(screen.getByText('What is the revenue?')).toBeInTheDocument();
    expect(screen.queryByText('What are the cash flows?')).not.toBeInTheDocument();
  });

  it('shows bookmarked items in bookmarks tab', async () => {
    const user = userEvent.setup();

    render(
      <QuestionHistory
        history={mockHistoryItems}
        onQuestionSelect={mockOnQuestionSelect}
      />
    );

    const bookmarksTab = screen.getByRole('tab', { name: /bookmarks/i });
    await user.click(bookmarksTab);

    expect(screen.getByText('What are the cash flows?')).toBeInTheDocument();
    expect(screen.queryByText('What is the revenue?')).not.toBeInTheDocument();
  });

  it('handles question selection', async () => {
    const user = userEvent.setup();

    render(
      <QuestionHistory
        history={mockHistoryItems}
        onQuestionSelect={mockOnQuestionSelect}
      />
    );

    const questionCard = screen.getByText('What is the revenue?').closest('[role="button"]') || 
                         screen.getByText('What is the revenue?').closest('div');
    
    if (questionCard) {
      await user.click(questionCard);
      expect(mockOnQuestionSelect).toHaveBeenCalledWith(mockHistoryItems[0]);
    }
  });

  it('shows empty state when no history', () => {
    render(
      <QuestionHistory
        history={[]}
        onQuestionSelect={mockOnQuestionSelect}
      />
    );

    expect(screen.getByText('No questions found')).toBeInTheDocument();
    expect(screen.getByText('Start asking questions to build your history')).toBeInTheDocument();
  });
});