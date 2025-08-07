/**
 * DocIQ™ Question History Component
 * 
 * Manages question history, bookmarks, and search functionality.
 */

import React, { useState, useMemo } from 'react';
import { 
  History, 
  Search, 
  Star, 
  Trash2, 
  Filter, 
  Calendar,
  TrendingUp,
  BookOpen,
  Clock,
  ChevronDown,
  MoreHorizontal
} from 'lucide-react';

import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Separator } from '@/components/ui/separator';
import { 
  DropdownMenu, 
  DropdownMenuContent, 
  DropdownMenuItem, 
  DropdownMenuTrigger,
  DropdownMenuSeparator,
  DropdownMenuLabel
} from '@/components/ui/dropdown-menu';
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

interface QAHistoryItem {
  question_id: string;
  question: string;
  answer: string;
  confidence_score: number;
  timestamp: string;
  user_rating?: number;
  bookmarked?: boolean;
  tags?: string[];
  document_count: number;
  processing_time_seconds?: number;
  category?: string;
}

interface QuestionHistoryProps {
  history: QAHistoryItem[];
  onQuestionSelect?: (item: QAHistoryItem) => void;
  onQuestionRerun?: (question: string) => void;
  onBookmarkToggle?: (questionId: string, bookmarked: boolean) => void;
  onDeleteQuestion?: (questionId: string) => void;
  onClearHistory?: () => void;
  className?: string;
}

export const QuestionHistory: React.FC<QuestionHistoryProps> = ({
  history,
  onQuestionSelect,
  onQuestionRerun,
  onBookmarkToggle,
  onDeleteQuestion,
  onClearHistory,
  className = ''
}) => {
  const [searchQuery, setSearchQuery] = useState('');
  const [sortBy, setSortBy] = useState<'timestamp' | 'rating' | 'confidence'>('timestamp');
  const [filterBy, setFilterBy] = useState<'all' | 'bookmarked' | 'high_confidence' | 'recent'>('all');
  const [selectedCategory, setSelectedCategory] = useState<string>('all');

  // Get unique categories from history
  const categories = useMemo(() => {
    const cats = new Set(history.map(item => item.category).filter(Boolean));
    return Array.from(cats);
  }, [history]);

  // Filter and sort history
  const filteredHistory = useMemo(() => {
    let filtered = history.filter(item => {
      // Search filter
      if (searchQuery) {
        const query = searchQuery.toLowerCase();
        if (!item.question.toLowerCase().includes(query) && 
            !item.answer.toLowerCase().includes(query)) {
          return false;
        }
      }

      // Category filter
      if (selectedCategory !== 'all' && item.category !== selectedCategory) {
        return false;
      }

      // Additional filters
      switch (filterBy) {
        case 'bookmarked':
          return item.bookmarked;
        case 'high_confidence':
          return item.confidence_score >= 0.8;
        case 'recent':
          const oneDayAgo = new Date(Date.now() - 24 * 60 * 60 * 1000);
          return new Date(item.timestamp) > oneDayAgo;
        default:
          return true;
      }
    });

    // Sort
    filtered.sort((a, b) => {
      switch (sortBy) {
        case 'rating':
          return (b.user_rating || 0) - (a.user_rating || 0);
        case 'confidence':
          return b.confidence_score - a.confidence_score;
        case 'timestamp':
        default:
          return new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime();
      }
    });

    return filtered;
  }, [history, searchQuery, sortBy, filterBy, selectedCategory]);

  // Group history by date
  const groupedHistory = useMemo(() => {
    const groups: { [key: string]: QAHistoryItem[] } = {};
    
    filteredHistory.forEach(item => {
      const date = new Date(item.timestamp).toDateString();
      if (!groups[date]) {
        groups[date] = [];
      }
      groups[date].push(item);
    });

    return groups;
  }, [filteredHistory]);

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString();
  };

  const getConfidenceColor = (score: number) => {
    if (score >= 0.8) return 'text-green-600 bg-green-50';
    if (score >= 0.6) return 'text-yellow-600 bg-yellow-50';
    return 'text-red-600 bg-red-50';
  };

  const getCategoryIcon = (category?: string) => {
    switch (category) {
      case 'balance_sheet':
        return <BookOpen className="h-3 w-3" />;
      case 'income_statement':
        return <TrendingUp className="h-3 w-3" />;
      case 'cash_flow':
        return <Clock className="h-3 w-3" />;
      default:
        return <Search className="h-3 w-3" />;
    }
  };

  const bookmarkedCount = history.filter(item => item.bookmarked).length;
  const averageConfidence = history.length > 0 
    ? history.reduce((sum, item) => sum + item.confidence_score, 0) / history.length 
    : 0;

  return (
    <div className={`space-y-4 ${className}`}>
      {/* Header with Stats */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <History className="h-5 w-5" />
          <h3 className="text-lg font-semibold">Question History</h3>
          <Badge variant="secondary">{history.length}</Badge>
        </div>
        
        <div className="flex items-center gap-4 text-sm text-muted-foreground">
          <div className="flex items-center gap-1">
            <Star className="h-4 w-4" />
            {bookmarkedCount} bookmarked
          </div>
          <div>
            Avg confidence: {Math.round(averageConfidence * 100)}%
          </div>
        </div>
      </div>

      {/* Search and Filters */}
      <Card>
        <CardContent className="p-4 space-y-4">
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <Input
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search questions and answers..."
                className="pl-10"
              />
            </div>
            
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="outline" size="sm">
                  <Filter className="h-4 w-4 mr-1" />
                  Filter
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                <DropdownMenuLabel>Filter by</DropdownMenuLabel>
                <DropdownMenuItem onClick={() => setFilterBy('all')}>
                  All Questions
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => setFilterBy('bookmarked')}>
                  Bookmarked Only
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => setFilterBy('high_confidence')}>
                  High Confidence (80%+)
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => setFilterBy('recent')}>
                  Recent (24h)
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
          </div>

          <div className="flex gap-2">
            <Select value={sortBy} onValueChange={(value: any) => setSortBy(value)}>
              <SelectTrigger className="w-[140px]">
                <SelectValue placeholder="Sort by" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="timestamp">Most Recent</SelectItem>
                <SelectItem value="rating">Highest Rated</SelectItem>
                <SelectItem value="confidence">Most Confident</SelectItem>
              </SelectContent>
            </Select>

            {categories.length > 0 && (
              <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                <SelectTrigger className="w-[140px]">
                  <SelectValue placeholder="Category" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">All Categories</SelectItem>
                  {categories.map(category => (
                    <SelectItem key={category} value={category}>
                      {category.replace('_', ' ')}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            )}

            {history.length > 0 && (
              <Button 
                variant="outline" 
                size="sm" 
                onClick={onClearHistory}
                className="text-red-600 hover:text-red-700"
              >
                <Trash2 className="h-4 w-4 mr-1" />
                Clear All
              </Button>
            )}
          </div>
        </CardContent>
      </Card>

      {/* History Content */}
      <Tabs defaultValue="grouped" className="space-y-4">
        <TabsList>
          <TabsTrigger value="grouped">By Date</TabsTrigger>
          <TabsTrigger value="list">List View</TabsTrigger>
          <TabsTrigger value="bookmarks">Bookmarks</TabsTrigger>
        </TabsList>

        <TabsContent value="grouped">
          <ScrollArea className="h-[500px]">
            {Object.keys(groupedHistory).length === 0 ? (
              <Card>
                <CardContent className="p-8 text-center">
                  <History className="h-12 w-12 mx-auto mb-4 text-muted-foreground opacity-50" />
                  <p className="text-muted-foreground">No questions found</p>
                  <p className="text-sm text-muted-foreground mt-1">
                    {searchQuery ? 'Try adjusting your search or filters' : 'Start asking questions to build your history'}
                  </p>
                </CardContent>
              </Card>
            ) : (
              <div className="space-y-6">
                {Object.entries(groupedHistory).map(([date, items]) => (
                  <div key={date}>
                    <div className="flex items-center gap-2 mb-3">
                      <Calendar className="h-4 w-4 text-muted-foreground" />
                      <h4 className="font-medium text-sm">{date}</h4>
                      <Badge variant="outline" className="text-xs">
                        {items.length}
                      </Badge>
                    </div>
                    
                    <div className="space-y-2">
                      {items.map((item) => (
                        <HistoryItem
                          key={item.question_id}
                          item={item}
                          onSelect={onQuestionSelect}
                          onRerun={onQuestionRerun}
                          onBookmarkToggle={onBookmarkToggle}
                          onDelete={onDeleteQuestion}
                          formatTimestamp={formatTimestamp}
                          getConfidenceColor={getConfidenceColor}
                          getCategoryIcon={getCategoryIcon}
                        />
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </ScrollArea>
        </TabsContent>

        <TabsContent value="list">
          <ScrollArea className="h-[500px]">
            <div className="space-y-2">
              {filteredHistory.map((item) => (
                <HistoryItem
                  key={item.question_id}
                  item={item}
                  onSelect={onQuestionSelect}
                  onRerun={onQuestionRerun}
                  onBookmarkToggle={onBookmarkToggle}
                  onDelete={onDeleteQuestion}
                  formatTimestamp={formatTimestamp}
                  getConfidenceColor={getConfidenceColor}
                  getCategoryIcon={getCategoryIcon}
                  showDate
                />
              ))}
            </div>
          </ScrollArea>
        </TabsContent>

        <TabsContent value="bookmarks">
          <ScrollArea className="h-[500px]">
            <div className="space-y-2">
              {history.filter(item => item.bookmarked).map((item) => (
                <HistoryItem
                  key={item.question_id}
                  item={item}
                  onSelect={onQuestionSelect}
                  onRerun={onQuestionRerun}
                  onBookmarkToggle={onBookmarkToggle}
                  onDelete={onDeleteQuestion}
                  formatTimestamp={formatTimestamp}
                  getConfidenceColor={getConfidenceColor}
                  getCategoryIcon={getCategoryIcon}
                  showDate
                />
              ))}
            </div>
          </ScrollArea>
        </TabsContent>
      </Tabs>
    </div>
  );
};

// History Item Component
interface HistoryItemProps {
  item: QAHistoryItem;
  onSelect?: (item: QAHistoryItem) => void;
  onRerun?: (question: string) => void;
  onBookmarkToggle?: (questionId: string, bookmarked: boolean) => void;
  onDelete?: (questionId: string) => void;
  formatTimestamp: (timestamp: string) => string;
  getConfidenceColor: (score: number) => string;
  getCategoryIcon: (category?: string) => React.ReactNode;
  showDate?: boolean;
}

const HistoryItem: React.FC<HistoryItemProps> = ({
  item,
  onSelect,
  onRerun,
  onBookmarkToggle,
  onDelete,
  formatTimestamp,
  getConfidenceColor,
  getCategoryIcon,
  showDate = false
}) => {
  return (
    <Card className="cursor-pointer hover:bg-muted/50 transition-colors">
      <CardContent className="p-4">
        <div className="flex items-start justify-between">
          <div className="flex-1 min-w-0" onClick={() => onSelect?.(item)}>
            <div className="flex items-center gap-2 mb-2">
              {getCategoryIcon(item.category)}
              <p className="font-medium text-sm truncate">
                {item.question}
              </p>
              {item.bookmarked && (
                <Star className="h-3 w-3 fill-current text-yellow-500 flex-shrink-0" />
              )}
            </div>
            
            <p className="text-xs text-muted-foreground line-clamp-2 mb-2">
              {item.answer.substring(0, 150)}...
            </p>
            
            <div className="flex items-center gap-3 text-xs text-muted-foreground">
              <div className="flex items-center gap-1">
                <Clock className="h-3 w-3" />
                {showDate ? new Date(item.timestamp).toLocaleString() : formatTimestamp(item.timestamp)}
              </div>
              
              <Badge 
                variant="outline" 
                className={`text-xs ${getConfidenceColor(item.confidence_score)}`}
              >
                {Math.round(item.confidence_score * 100)}%
              </Badge>
              
              {item.user_rating && (
                <div className="flex items-center gap-1">
                  <Star className="h-3 w-3 fill-current text-yellow-500" />
                  <span>{item.user_rating}</span>
                </div>
              )}
              
              <span>{item.document_count} docs</span>
              
              {item.processing_time_seconds && (
                <span>{item.processing_time_seconds.toFixed(1)}s</span>
              )}
            </div>
          </div>

          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="sm" className="h-8 w-8 p-0">
                <MoreHorizontal className="h-4 w-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuItem onClick={() => onRerun?.(item.question)}>
                Re-run Question
              </DropdownMenuItem>
              <DropdownMenuItem 
                onClick={() => onBookmarkToggle?.(item.question_id, !item.bookmarked)}
              >
                {item.bookmarked ? 'Remove Bookmark' : 'Add Bookmark'}
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem 
                onClick={() => onDelete?.(item.question_id)}
                className="text-red-600"
              >
                Delete
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </CardContent>
    </Card>
  );
};

export default QuestionHistory;