/**
 * DocIQ™ Q&A Interface Component
 * 
 * Chat-like interface for natural language questions about financial documents.
 * Features question input, answer display with citations, and question history.
 */

import React, { useState, useRef, useEffect } from 'react';
import { Send, BookOpen, Clock, ThumbsUp, ThumbsDown, Copy, Star } from 'lucide-react';

import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Badge } from '@/components/ui/badge';
import { Avatar, AvatarFallback } from '@/components/ui/avatar';
import { Separator } from '@/components/ui/separator';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Progress } from '@/components/ui/progress';

interface Citation {
  document_id: string;
  document_title?: string;
  page_number?: number;
  section?: string;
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
  follow_up_questions: string[];
  limitations: string[];
  timestamp: string;
  processing_time_seconds?: number;
  user_rating?: number;
}

interface QAInterfaceProps {
  documentIds?: string[];
  onQuestionSubmit?: (question: string) => Promise<QAAnswer>;
  onRateAnswer?: (questionId: string, rating: number, feedback?: string) => Promise<void>;
  className?: string;
}

export const QAInterface: React.FC<QAInterfaceProps> = ({
  documentIds = [],
  onQuestionSubmit,
  onRateAnswer,
  className = ''
}) => {
  const [question, setQuestion] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [qaHistory, setQaHistory] = useState<QAAnswer[]>([]);
  const [selectedAnswer, setSelectedAnswer] = useState<QAAnswer | null>(null);
  const [suggestedQuestions, setSuggestedQuestions] = useState<string[]>([
    "What are the company's total assets?",
    "What was the revenue for the latest period?",
    "How much cash does the company have?",
    "What are the main risk factors?",
    "What is the company's debt level?",
    "How did quarterly results compare to last year?"
  ]);
  
  const scrollAreaRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  // Auto-scroll to bottom when new answers are added
  useEffect(() => {
    if (scrollAreaRef.current) {
      scrollAreaRef.current.scrollTop = scrollAreaRef.current.scrollHeight;
    }
  }, [qaHistory]);

  const handleSubmitQuestion = async (questionText: string) => {
    if (!questionText.trim() || !onQuestionSubmit) return;

    setIsLoading(true);
    try {
      const answer = await onQuestionSubmit(questionText.trim());
      setQaHistory(prev => [...prev, answer]);
      setQuestion('');
      
      // Update suggested questions based on answer
      if (answer.follow_up_questions.length > 0) {
        setSuggestedQuestions(answer.follow_up_questions);
      }
    } catch (error) {
      console.error('Failed to get answer:', error);
      // TODO: Show error toast
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmitQuestion(question);
    }
  };

  const handleRateAnswer = async (answer: QAAnswer, rating: number) => {
    if (!onRateAnswer) return;
    
    try {
      await onRateAnswer(answer.question_id, rating);
      
      // Update the answer in history with the rating
      setQaHistory(prev => 
        prev.map(qa => 
          qa.question_id === answer.question_id 
            ? { ...qa, user_rating: rating }
            : qa
        )
      );
    } catch (error) {
      console.error('Failed to rate answer:', error);
    }
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    // TODO: Show success toast
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString();
  };

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600';
    if (score >= 0.6) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getConfidenceLabel = (score: number) => {
    if (score >= 0.8) return 'High';
    if (score >= 0.6) return 'Medium';
    return 'Low';
  };

  return (
    <div className={`flex flex-col h-full ${className}`}>
      <Tabs defaultValue="chat" className="flex-1 flex flex-col">
        <TabsList className="grid w-full grid-cols-3">
          <TabsTrigger value="chat">Q&A Chat</TabsTrigger>
          <TabsTrigger value="history">History</TabsTrigger>
          <TabsTrigger value="suggestions">Suggestions</TabsTrigger>
        </TabsList>

        <TabsContent value="chat" className="flex-1 flex flex-col space-y-4">
          {/* Chat Messages Area */}
          <Card className="flex-1 flex flex-col">
            <CardHeader className="pb-3">
              <CardTitle className="flex items-center gap-2">
                <BookOpen className="h-5 w-5" />
                Financial Document Q&A
              </CardTitle>
              {documentIds.length > 0 && (
                <div className="text-sm text-muted-foreground">
                  Searching across {documentIds.length} document{documentIds.length !== 1 ? 's' : ''}
                </div>
              )}
            </CardHeader>
            
            <CardContent className="flex-1 flex flex-col p-0">
              <ScrollArea className="flex-1 px-6" ref={scrollAreaRef}>
                <div className="space-y-6 pb-4">
                  {qaHistory.length === 0 ? (
                    <div className="text-center text-muted-foreground py-8">
                      <BookOpen className="h-12 w-12 mx-auto mb-4 opacity-50" />
                      <p>Ask a question about your financial documents</p>
                      <p className="text-sm">I can help you find specific information, analyze trends, and explain financial data.</p>
                    </div>
                  ) : (
                    qaHistory.map((qa, index) => (
                      <div key={qa.question_id} className="space-y-4">
                        {/* Question */}
                        <div className="flex justify-end">
                          <div className="bg-primary text-primary-foreground rounded-lg px-4 py-2 max-w-[80%]">
                            <p>{qa.question}</p>
                            <div className="text-xs opacity-75 mt-1">
                              {formatTimestamp(qa.timestamp)}
                            </div>
                          </div>
                        </div>

                        {/* Answer */}
                        <div className="flex justify-start">
                          <div className="flex gap-3 max-w-[90%]">
                            <Avatar className="h-8 w-8 mt-1">
                              <AvatarFallback>DQ</AvatarFallback>
                            </Avatar>
                            
                            <div className="bg-muted rounded-lg px-4 py-3 flex-1">
                              <div className="prose prose-sm max-w-none">
                                <p className="whitespace-pre-wrap">{qa.answer}</p>
                              </div>

                              {/* Quality Metrics */}
                              <div className="flex items-center gap-4 mt-3 text-xs text-muted-foreground">
                                <div className="flex items-center gap-1">
                                  <span>Confidence:</span>
                                  <Badge variant="outline" className={getConfidenceColor(qa.confidence_score)}>
                                    {getConfidenceLabel(qa.confidence_score)} ({Math.round(qa.confidence_score * 100)}%)
                                  </Badge>
                                </div>
                                {qa.processing_time_seconds && (
                                  <div className="flex items-center gap-1">
                                    <Clock className="h-3 w-3" />
                                    {qa.processing_time_seconds.toFixed(1)}s
                                  </div>
                                )}
                              </div>

                              {/* Citations */}
                              {qa.citations.length > 0 && (
                                <div className="mt-3 pt-3 border-t">
                                  <div className="text-xs font-medium text-muted-foreground mb-2">Sources:</div>
                                  <div className="space-y-1">
                                    {qa.citations.slice(0, 3).map((citation, idx) => (
                                      <div key={idx} className="text-xs bg-background rounded p-2">
                                        <div className="font-medium">
                                          {citation.document_title || citation.document_id}
                                          {citation.page_number && ` (Page ${citation.page_number})`}
                                          {citation.section && ` - ${citation.section}`}
                                        </div>
                                        {citation.text_excerpt && (
                                          <div className="text-muted-foreground mt-1 italic">
                                            "{citation.text_excerpt.substring(0, 100)}..."
                                          </div>
                                        )}
                                      </div>
                                    ))}
                                    {qa.citations.length > 3 && (
                                      <div className="text-xs text-muted-foreground">
                                        +{qa.citations.length - 3} more sources
                                      </div>
                                    )}
                                  </div>
                                </div>
                              )}

                              {/* Limitations */}
                              {qa.limitations.length > 0 && (
                                <Alert className="mt-3">
                                  <AlertDescription className="text-xs">
                                    <strong>Limitations:</strong> {qa.limitations.join(', ')}
                                  </AlertDescription>
                                </Alert>
                              )}

                              {/* Follow-up Questions */}
                              {qa.follow_up_questions.length > 0 && (
                                <div className="mt-3 pt-3 border-t">
                                  <div className="text-xs font-medium text-muted-foreground mb-2">
                                    Related questions:
                                  </div>
                                  <div className="flex flex-wrap gap-1">
                                    {qa.follow_up_questions.map((followUp, idx) => (
                                      <Button
                                        key={idx}
                                        variant="outline"
                                        size="sm"
                                        className="text-xs h-6"
                                        onClick={() => handleSubmitQuestion(followUp)}
                                      >
                                        {followUp}
                                      </Button>
                                    ))}
                                  </div>
                                </div>
                              )}

                              {/* Actions */}
                              <div className="flex items-center justify-between mt-3 pt-3 border-t">
                                <div className="flex items-center gap-1">
                                  <Button
                                    variant="ghost"
                                    size="sm"
                                    onClick={() => copyToClipboard(qa.answer)}
                                  >
                                    <Copy className="h-3 w-3" />
                                  </Button>
                                  <Button
                                    variant="ghost"
                                    size="sm"
                                    onClick={() => setSelectedAnswer(qa)}
                                  >
                                    <BookOpen className="h-3 w-3" />
                                  </Button>
                                </div>

                                {/* Rating */}
                                <div className="flex items-center gap-1">
                                  <Button
                                    variant={qa.user_rating === 5 ? "default" : "ghost"}
                                    size="sm"
                                    onClick={() => handleRateAnswer(qa, 5)}
                                  >
                                    <ThumbsUp className="h-3 w-3" />
                                  </Button>
                                  <Button
                                    variant={qa.user_rating === 1 ? "destructive" : "ghost"}
                                    size="sm"
                                    onClick={() => handleRateAnswer(qa, 1)}
                                  >
                                    <ThumbsDown className="h-3 w-3" />
                                  </Button>
                                </div>
                              </div>
                            </div>
                          </div>
                        </div>

                        {index < qaHistory.length - 1 && <Separator />}
                      </div>
                    ))
                  )}

                  {/* Loading indicator */}
                  {isLoading && (
                    <div className="flex justify-start">
                      <div className="flex gap-3">
                        <Avatar className="h-8 w-8">
                          <AvatarFallback>DQ</AvatarFallback>
                        </Avatar>
                        <div className="bg-muted rounded-lg px-4 py-3">
                          <div className="flex items-center gap-2">
                            <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-primary"></div>
                            <span className="text-sm text-muted-foreground">Analyzing documents...</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  )}
                </div>
              </ScrollArea>

              {/* Input Area */}
              <div className="border-t p-4">
                <div className="flex gap-2">
                  <Textarea
                    ref={inputRef}
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    onKeyPress={handleKeyPress}
                    placeholder="Ask a question about your financial documents..."
                    className="min-h-[40px] max-h-[120px] resize-none"
                    disabled={isLoading}
                  />
                  <Button
                    onClick={() => handleSubmitQuestion(question)}
                    disabled={!question.trim() || isLoading}
                    size="sm"
                  >
                    <Send className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="history" className="flex-1">
          <Card className="h-full">
            <CardHeader>
              <CardTitle>Question History</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-[400px]">
                {qaHistory.length === 0 ? (
                  <div className="text-center text-muted-foreground py-8">
                    <Clock className="h-12 w-12 mx-auto mb-4 opacity-50" />
                    <p>No questions asked yet</p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {qaHistory.map((qa) => (
                      <Card key={qa.question_id} className="cursor-pointer hover:bg-muted/50">
                        <CardContent className="p-4">
                          <div className="flex items-start justify-between">
                            <div className="flex-1">
                              <p className="font-medium text-sm">{qa.question}</p>
                              <p className="text-xs text-muted-foreground mt-1">
                                {formatTimestamp(qa.timestamp)}
                              </p>
                            </div>
                            <div className="flex items-center gap-2">
                              <Badge variant="outline" className={getConfidenceColor(qa.confidence_score)}>
                                {Math.round(qa.confidence_score * 100)}%
                              </Badge>
                              {qa.user_rating && (
                                <div className="flex items-center">
                                  <Star className="h-3 w-3 fill-current text-yellow-500" />
                                  <span className="text-xs ml-1">{qa.user_rating}</span>
                                </div>
                              )}
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                )}
              </ScrollArea>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="suggestions" className="flex-1">
          <Card className="h-full">
            <CardHeader>
              <CardTitle>Suggested Questions</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid gap-2">
                {suggestedQuestions.map((suggestion, index) => (
                  <Button
                    key={index}
                    variant="outline"
                    className="justify-start text-left h-auto p-3"
                    onClick={() => handleSubmitQuestion(suggestion)}
                    disabled={isLoading}
                  >
                    {suggestion}
                  </Button>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default QAInterface;