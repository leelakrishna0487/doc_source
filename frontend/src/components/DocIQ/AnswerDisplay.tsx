/**
 * DocIQ™ Answer Display Component
 * 
 * Displays Q&A answers with citations, confidence scores, and interactive features.
 */

import React, { useState } from 'react';
import { 
  BookOpen, 
  ExternalLink, 
  Copy, 
  ThumbsUp, 
  ThumbsDown, 
  AlertTriangle,
  Clock,
  Star,
  ChevronDown,
  ChevronUp
} from 'lucide-react';

import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Separator } from '@/components/ui/separator';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible';
import { Textarea } from '@/components/ui/textarea';

interface Citation {
  document_id: string;
  document_title?: string;
  page_number?: number;
  section?: string;
  table_number?: number;
  text_excerpt?: string;
  confidence_score: number;
}

interface QAAnswer {
  question_id: string;
  question: string;
  answer: string;
  confidence_score: number;
  completeness_score?: number;
  relevance_score?: number;
  citations: Citation[];
  source_documents: string[];
  primary_sources: string[];
  answer_scope?: string;
  limitations: string[];
  assumptions: string[];
  follow_up_questions: string[];
  related_topics: string[];
  suggested_analysis: string[];
  timestamp: string;
  model_used: string;
  processing_time_seconds?: number;
  retrieval_method: string;
  user_rating?: number;
  user_feedback?: string;
}

interface AnswerDisplayProps {
  answer: QAAnswer;
  onRate?: (questionId: string, rating: number, feedback?: string) => void;
  onCopy?: (text: string) => void;
  onCitationClick?: (citation: Citation) => void;
  onFollowUpClick?: (question: string) => void;
  showMetadata?: boolean;
  className?: string;
}

export const AnswerDisplay: React.FC<AnswerDisplayProps> = ({
  answer,
  onRate,
  onCopy,
  onCitationClick,
  onFollowUpClick,
  showMetadata = true,
  className = ''
}) => {
  const [showAllCitations, setShowAllCitations] = useState(false);
  const [showFeedback, setShowFeedback] = useState(false);
  const [feedbackText, setFeedbackText] = useState('');
  const [expandedSections, setExpandedSections] = useState({
    limitations: false,
    assumptions: false,
    metadata: false
  });

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600 bg-green-50 border-green-200';
    if (score >= 0.6) return 'text-yellow-600 bg-yellow-50 border-yellow-200';
    return 'text-red-600 bg-red-50 border-red-200';
  };

  const getConfidenceLabel = (score: number) => {
    if (score >= 0.8) return 'High Confidence';
    if (score >= 0.6) return 'Medium Confidence';
    return 'Low Confidence';
  };

  const handleRating = (rating: number) => {
    if (onRate) {
      onRate(answer.question_id, rating, feedbackText || undefined);
      if (rating <= 2) {
        setShowFeedback(true);
      }
    }
  };

  const handleCopy = () => {
    const textToCopy = `Q: ${answer.question}\n\nA: ${answer.answer}\n\nSources: ${answer.citations.map(c => c.document_title || c.document_id).join(', ')}`;
    if (onCopy) {
      onCopy(textToCopy);
    } else {
      navigator.clipboard.writeText(textToCopy);
    }
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleString();
  };

  const toggleSection = (section: keyof typeof expandedSections) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const visibleCitations = showAllCitations ? answer.citations : answer.citations.slice(0, 3);

  return (
    <Card className={`${className}`}>
      <CardHeader className="pb-4">
        <div className="flex items-start justify-between">
          <CardTitle className="text-lg font-semibold">
            {answer.question}
          </CardTitle>
          <div className="flex items-center gap-2">
            <Badge 
              variant="outline" 
              className={getConfidenceColor(answer.confidence_score)}
            >
              {getConfidenceLabel(answer.confidence_score)} ({Math.round(answer.confidence_score * 100)}%)
            </Badge>
          </div>
        </div>
        
        {showMetadata && (
          <div className="flex items-center gap-4 text-xs text-muted-foreground">
            <div className="flex items-center gap-1">
              <Clock className="h-3 w-3" />
              {formatTimestamp(answer.timestamp)}
            </div>
            {answer.processing_time_seconds && (
              <div>
                Processed in {answer.processing_time_seconds.toFixed(1)}s
              </div>
            )}
            <div>
              Model: {answer.model_used}
            </div>
          </div>
        )}
      </CardHeader>

      <CardContent className="space-y-6">
        {/* Answer Text */}
        <div className="prose prose-sm max-w-none">
          <div className="whitespace-pre-wrap text-sm leading-relaxed">
            {answer.answer}
          </div>
        </div>

        {/* Quality Metrics */}
        {(answer.completeness_score || answer.relevance_score) && (
          <div className="space-y-2">
            <div className="text-sm font-medium">Answer Quality</div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {answer.completeness_score && (
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span>Completeness</span>
                    <span>{Math.round(answer.completeness_score * 100)}%</span>
                  </div>
                  <Progress value={answer.completeness_score * 100} className="h-2" />
                </div>
              )}
              {answer.relevance_score && (
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span>Relevance</span>
                    <span>{Math.round(answer.relevance_score * 100)}%</span>
                  </div>
                  <Progress value={answer.relevance_score * 100} className="h-2" />
                </div>
              )}
            </div>
          </div>
        )}

        {/* Answer Scope */}
        {answer.answer_scope && (
          <Alert>
            <AlertTriangle className="h-4 w-4" />
            <AlertDescription>
              <strong>Scope:</strong> {answer.answer_scope}
            </AlertDescription>
          </Alert>
        )}

        {/* Citations */}
        {answer.citations.length > 0 && (
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="text-sm font-medium flex items-center gap-2">
                <BookOpen className="h-4 w-4" />
                Sources ({answer.citations.length})
              </h4>
              {answer.citations.length > 3 && (
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowAllCitations(!showAllCitations)}
                >
                  {showAllCitations ? 'Show Less' : 'Show All'}
                </Button>
              )}
            </div>
            
            <div className="space-y-2">
              {visibleCitations.map((citation, index) => (
                <Card 
                  key={index} 
                  className="p-3 cursor-pointer hover:bg-muted/50 transition-colors"
                  onClick={() => onCitationClick?.(citation)}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-1">
                        <span className="font-medium text-sm">
                          {citation.document_title || citation.document_id}
                        </span>
                        {citation.page_number && (
                          <Badge variant="outline" className="text-xs">
                            Page {citation.page_number}
                          </Badge>
                        )}
                        {citation.section && (
                          <Badge variant="secondary" className="text-xs">
                            {citation.section}
                          </Badge>
                        )}
                      </div>
                      
                      {citation.text_excerpt && (
                        <p className="text-xs text-muted-foreground italic mt-1">
                          "{citation.text_excerpt.length > 150 
                            ? citation.text_excerpt.substring(0, 150) + '...' 
                            : citation.text_excerpt}"
                        </p>
                      )}
                    </div>
                    
                    <div className="flex items-center gap-2 ml-2">
                      <Badge 
                        variant="outline" 
                        className={`text-xs ${getConfidenceColor(citation.confidence_score)}`}
                      >
                        {Math.round(citation.confidence_score * 100)}%
                      </Badge>
                      <ExternalLink className="h-3 w-3 text-muted-foreground" />
                    </div>
                  </div>
                </Card>
              ))}
            </div>
          </div>
        )}

        {/* Limitations */}
        {answer.limitations.length > 0 && (
          <Collapsible 
            open={expandedSections.limitations} 
            onOpenChange={() => toggleSection('limitations')}
          >
            <CollapsibleTrigger asChild>
              <Button variant="ghost" className="w-full justify-between p-0 h-auto">
                <div className="flex items-center gap-2">
                  <AlertTriangle className="h-4 w-4 text-yellow-600" />
                  <span className="text-sm font-medium">Limitations ({answer.limitations.length})</span>
                </div>
                {expandedSections.limitations ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              </Button>
            </CollapsibleTrigger>
            <CollapsibleContent className="mt-2">
              <Alert>
                <AlertDescription>
                  <ul className="list-disc list-inside space-y-1 text-sm">
                    {answer.limitations.map((limitation, index) => (
                      <li key={index}>{limitation}</li>
                    ))}
                  </ul>
                </AlertDescription>
              </Alert>
            </CollapsibleContent>
          </Collapsible>
        )}

        {/* Assumptions */}
        {answer.assumptions.length > 0 && (
          <Collapsible 
            open={expandedSections.assumptions} 
            onOpenChange={() => toggleSection('assumptions')}
          >
            <CollapsibleTrigger asChild>
              <Button variant="ghost" className="w-full justify-between p-0 h-auto">
                <div className="flex items-center gap-2">
                  <AlertTriangle className="h-4 w-4 text-blue-600" />
                  <span className="text-sm font-medium">Assumptions ({answer.assumptions.length})</span>
                </div>
                {expandedSections.assumptions ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              </Button>
            </CollapsibleTrigger>
            <CollapsibleContent className="mt-2">
              <Alert>
                <AlertDescription>
                  <ul className="list-disc list-inside space-y-1 text-sm">
                    {answer.assumptions.map((assumption, index) => (
                      <li key={index}>{assumption}</li>
                    ))}
                  </ul>
                </AlertDescription>
              </Alert>
            </CollapsibleContent>
          </Collapsible>
        )}

        {/* Follow-up Questions */}
        {answer.follow_up_questions.length > 0 && (
          <div className="space-y-3">
            <h4 className="text-sm font-medium">Related Questions</h4>
            <div className="flex flex-wrap gap-2">
              {answer.follow_up_questions.map((question, index) => (
                <Button
                  key={index}
                  variant="outline"
                  size="sm"
                  className="text-xs h-auto py-2 px-3"
                  onClick={() => onFollowUpClick?.(question)}
                >
                  {question}
                </Button>
              ))}
            </div>
          </div>
        )}

        {/* Related Topics */}
        {answer.related_topics.length > 0 && (
          <div className="space-y-2">
            <h4 className="text-sm font-medium">Related Topics</h4>
            <div className="flex flex-wrap gap-1">
              {answer.related_topics.map((topic, index) => (
                <Badge key={index} variant="secondary" className="text-xs">
                  {topic}
                </Badge>
              ))}
            </div>
          </div>
        )}

        <Separator />

        {/* Actions */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="sm" onClick={handleCopy}>
              <Copy className="h-4 w-4 mr-1" />
              Copy
            </Button>
          </div>

          {/* Rating */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-muted-foreground">Rate this answer:</span>
            <div className="flex items-center gap-1">
              {[1, 2, 3, 4, 5].map((rating) => (
                <Button
                  key={rating}
                  variant={answer.user_rating === rating ? "default" : "ghost"}
                  size="sm"
                  onClick={() => handleRating(rating)}
                  className="h-8 w-8 p-0"
                >
                  <Star 
                    className={`h-3 w-3 ${
                      answer.user_rating && answer.user_rating >= rating 
                        ? 'fill-current' 
                        : ''
                    }`} 
                  />
                </Button>
              ))}
            </div>
          </div>
        </div>

        {/* Feedback */}
        {showFeedback && (
          <div className="space-y-2">
            <label className="text-sm font-medium">
              Help us improve (optional):
            </label>
            <Textarea
              value={feedbackText}
              onChange={(e) => setFeedbackText(e.target.value)}
              placeholder="What could be better about this answer?"
              className="min-h-[60px]"
            />
            <div className="flex gap-2">
              <Button 
                size="sm" 
                onClick={() => {
                  if (onRate) {
                    onRate(answer.question_id, answer.user_rating || 1, feedbackText);
                  }
                  setShowFeedback(false);
                }}
              >
                Submit Feedback
              </Button>
              <Button 
                variant="ghost" 
                size="sm" 
                onClick={() => setShowFeedback(false)}
              >
                Cancel
              </Button>
            </div>
          </div>
        )}

        {/* Technical Metadata */}
        {showMetadata && (
          <Collapsible 
            open={expandedSections.metadata} 
            onOpenChange={() => toggleSection('metadata')}
          >
            <CollapsibleTrigger asChild>
              <Button variant="ghost" className="w-full justify-between p-0 h-auto">
                <span className="text-xs text-muted-foreground">Technical Details</span>
                {expandedSections.metadata ? <ChevronUp className="h-3 w-3" /> : <ChevronDown className="h-3 w-3" />}
              </Button>
            </CollapsibleTrigger>
            <CollapsibleContent className="mt-2">
              <div className="text-xs text-muted-foreground space-y-1 bg-muted p-3 rounded">
                <div>Question ID: {answer.question_id}</div>
                <div>Model: {answer.model_used}</div>
                <div>Retrieval Method: {answer.retrieval_method}</div>
                <div>Source Documents: {answer.source_documents.length}</div>
                <div>Primary Sources: {answer.primary_sources.length}</div>
                {answer.processing_time_seconds && (
                  <div>Processing Time: {answer.processing_time_seconds.toFixed(3)}s</div>
                )}
              </div>
            </CollapsibleContent>
          </Collapsible>
        )}
      </CardContent>
    </Card>
  );
};

export default AnswerDisplay;