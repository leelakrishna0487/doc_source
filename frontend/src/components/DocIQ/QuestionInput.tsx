/**
 * DocIQ™ Question Input Component
 * 
 * Enhanced input component with auto-suggestions, validation, and smart features.
 */

import React, { useState, useRef, useEffect } from 'react';
import { Search, Send, Lightbulb, X } from 'lucide-react';

import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';

interface QuestionSuggestion {
  text: string;
  category: string;
  confidence: number;
}

interface QuestionInputProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: (question: string) => void;
  suggestions?: QuestionSuggestion[];
  placeholder?: string;
  disabled?: boolean;
  maxLength?: number;
  showSuggestions?: boolean;
  className?: string;
}

export const QuestionInput: React.FC<QuestionInputProps> = ({
  value,
  onChange,
  onSubmit,
  suggestions = [],
  placeholder = "Ask a question about your financial documents...",
  disabled = false,
  maxLength = 500,
  showSuggestions = true,
  className = ''
}) => {
  const [isFocused, setIsFocused] = useState(false);
  const [filteredSuggestions, setFilteredSuggestions] = useState<QuestionSuggestion[]>([]);
  const [selectedSuggestionIndex, setSelectedSuggestionIndex] = useState(-1);
  const [showSuggestionPanel, setShowSuggestionPanel] = useState(false);
  
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const suggestionsRef = useRef<HTMLDivElement>(null);

  // Filter suggestions based on input
  useEffect(() => {
    if (!value.trim() || !showSuggestions) {
      setFilteredSuggestions([]);
      setShowSuggestionPanel(false);
      return;
    }

    const filtered = suggestions.filter(suggestion =>
      suggestion.text.toLowerCase().includes(value.toLowerCase()) ||
      suggestion.category.toLowerCase().includes(value.toLowerCase())
    ).slice(0, 6); // Limit to 6 suggestions

    setFilteredSuggestions(filtered);
    setShowSuggestionPanel(filtered.length > 0 && isFocused);
    setSelectedSuggestionIndex(-1);
  }, [value, suggestions, showSuggestions, isFocused]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (showSuggestionPanel && filteredSuggestions.length > 0) {
      switch (e.key) {
        case 'ArrowDown':
          e.preventDefault();
          setSelectedSuggestionIndex(prev => 
            prev < filteredSuggestions.length - 1 ? prev + 1 : 0
          );
          break;
        case 'ArrowUp':
          e.preventDefault();
          setSelectedSuggestionIndex(prev => 
            prev > 0 ? prev - 1 : filteredSuggestions.length - 1
          );
          break;
        case 'Enter':
          if (selectedSuggestionIndex >= 0) {
            e.preventDefault();
            handleSelectSuggestion(filteredSuggestions[selectedSuggestionIndex]);
            return;
          }
          break;
        case 'Escape':
          e.preventDefault();
          setShowSuggestionPanel(false);
          setSelectedSuggestionIndex(-1);
          return;
      }
    }

    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handleSubmit = () => {
    if (value.trim() && !disabled) {
      onSubmit(value.trim());
      setShowSuggestionPanel(false);
    }
  };

  const handleSelectSuggestion = (suggestion: QuestionSuggestion) => {
    onChange(suggestion.text);
    setShowSuggestionPanel(false);
    setSelectedSuggestionIndex(-1);
    
    // Focus back to textarea
    setTimeout(() => {
      textareaRef.current?.focus();
    }, 0);
  };

  const handleFocus = () => {
    setIsFocused(true);
    if (filteredSuggestions.length > 0) {
      setShowSuggestionPanel(true);
    }
  };

  const handleBlur = () => {
    // Delay hiding suggestions to allow clicking on them
    setTimeout(() => {
      setIsFocused(false);
      setShowSuggestionPanel(false);
      setSelectedSuggestionIndex(-1);
    }, 200);
  };

  const getCategoryColor = (category: string) => {
    const colors = {
      'balance_sheet': 'bg-blue-100 text-blue-800',
      'income_statement': 'bg-green-100 text-green-800',
      'cash_flow': 'bg-purple-100 text-purple-800',
      'ratios': 'bg-orange-100 text-orange-800',
      'trends': 'bg-pink-100 text-pink-800',
      'general': 'bg-gray-100 text-gray-800'
    };
    return colors[category as keyof typeof colors] || colors.general;
  };

  const getQuestionType = (question: string) => {
    const lowerQuestion = question.toLowerCase();
    if (lowerQuestion.includes('asset') || lowerQuestion.includes('liability') || lowerQuestion.includes('equity')) {
      return 'balance_sheet';
    }
    if (lowerQuestion.includes('revenue') || lowerQuestion.includes('income') || lowerQuestion.includes('profit')) {
      return 'income_statement';
    }
    if (lowerQuestion.includes('cash') || lowerQuestion.includes('flow')) {
      return 'cash_flow';
    }
    if (lowerQuestion.includes('ratio') || lowerQuestion.includes('margin') || lowerQuestion.includes('return')) {
      return 'ratios';
    }
    if (lowerQuestion.includes('trend') || lowerQuestion.includes('compare') || lowerQuestion.includes('change')) {
      return 'trends';
    }
    return 'general';
  };

  const characterCount = value.length;
  const isNearLimit = characterCount > maxLength * 0.8;
  const isOverLimit = characterCount > maxLength;

  return (
    <div className={`relative ${className}`}>
      <div className="relative">
        <Textarea
          ref={textareaRef}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          onKeyDown={handleKeyDown}
          onFocus={handleFocus}
          onBlur={handleBlur}
          placeholder={placeholder}
          disabled={disabled}
          maxLength={maxLength}
          className={`min-h-[60px] max-h-[120px] resize-none pr-12 ${
            isOverLimit ? 'border-red-500 focus:border-red-500' : ''
          }`}
        />
        
        <div className="absolute right-2 top-2 flex items-center gap-1">
          {showSuggestions && filteredSuggestions.length > 0 && (
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setShowSuggestionPanel(!showSuggestionPanel)}
              className="h-6 w-6 p-0"
            >
              <Lightbulb className="h-3 w-3" />
            </Button>
          )}
          
          <Button
            onClick={handleSubmit}
            disabled={!value.trim() || disabled || isOverLimit}
            size="sm"
            className="h-6 w-6 p-0"
          >
            <Send className="h-3 w-3" />
          </Button>
        </div>
      </div>

      {/* Character count */}
      <div className="flex justify-between items-center mt-1 text-xs">
        <div className="text-muted-foreground">
          {value.trim() && (
            <span>
              Press Enter to send, Shift+Enter for new line
            </span>
          )}
        </div>
        <div className={`${
          isOverLimit ? 'text-red-500' : 
          isNearLimit ? 'text-yellow-600' : 
          'text-muted-foreground'
        }`}>
          {characterCount}/{maxLength}
        </div>
      </div>

      {/* Suggestions Panel */}
      {showSuggestionPanel && filteredSuggestions.length > 0 && (
        <Card className="absolute top-full left-0 right-0 z-50 mt-1 shadow-lg">
          <CardContent className="p-0">
            <div className="flex items-center justify-between p-3 border-b">
              <div className="flex items-center gap-2">
                <Lightbulb className="h-4 w-4 text-muted-foreground" />
                <span className="text-sm font-medium">Suggested Questions</span>
              </div>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setShowSuggestionPanel(false)}
                className="h-6 w-6 p-0"
              >
                <X className="h-3 w-3" />
              </Button>
            </div>
            
            <ScrollArea className="max-h-[200px]">
              <div className="p-2">
                {filteredSuggestions.map((suggestion, index) => (
                  <div
                    key={index}
                    className={`flex items-start gap-3 p-2 rounded cursor-pointer transition-colors ${
                      index === selectedSuggestionIndex 
                        ? 'bg-accent' 
                        : 'hover:bg-muted'
                    }`}
                    onClick={() => handleSelectSuggestion(suggestion)}
                  >
                    <Search className="h-4 w-4 text-muted-foreground mt-0.5 flex-shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium truncate">
                        {suggestion.text}
                      </p>
                      <div className="flex items-center gap-2 mt-1">
                        <Badge 
                          variant="secondary" 
                          className={`text-xs ${getCategoryColor(suggestion.category)}`}
                        >
                          {suggestion.category.replace('_', ' ')}
                        </Badge>
                        {suggestion.confidence > 0.8 && (
                          <Badge variant="outline" className="text-xs">
                            Popular
                          </Badge>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </ScrollArea>
          </CardContent>
        </Card>
      )}
    </div>
  );
};

export default QuestionInput;