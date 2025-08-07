/**
 * DocIQ™ Change Detection Interface
 * 
 * Provides side-by-side document comparison with change highlighting,
 * change summary dashboard, and drill-down functionality for detailed analysis.
 */

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Separator } from '@/components/ui/separator';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  Table, 
  TableBody, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from '@/components/ui/table';
import { 
  AlertTriangle, 
  TrendingUp, 
  TrendingDown, 
  Minus, 
  Plus, 
  Eye,
  Download,
  Filter,
  RefreshCw
} from 'lucide-react';

// Types for change detection
interface FinancialLineItemChange {
  line_item_name: string;
  category: 'balance_sheet' | 'income_statement' | 'cash_flow' | 'metadata';
  change_type: 'addition' | 'modification' | 'deletion' | 'reclassification';
  significance_level: 'critical' | 'high' | 'medium' | 'low' | 'negligible';
  old_value?: number;
  new_value?: number;
  absolute_change?: number;
  percentage_change?: number;
  description: string;
  requires_attention: boolean;
  confidence_score: number;
}

interface ComparisonSummary {
  old_document_id: string;
  new_document_id: string;
  old_document_period?: string;
  new_document_period?: string;
  total_changes: number;
  critical_changes: number;
  high_significance_changes: number;
  medium_significance_changes: number;
  low_significance_changes: number;
  balance_sheet_changes: number;
  income_statement_changes: number;
  cash_flow_changes: number;
  metadata_changes: number;
  major_changes_summary: string[];
  analyst_attention_items: string[];
  overall_change_magnitude: 'critical' | 'high' | 'medium' | 'low';
  change_assessment: string;
}

interface ChangeDetectionResult {
  comparison_summary: ComparisonSummary;
  line_item_changes: FinancialLineItemChange[];
  key_findings: string[];
  recommendations: string[];
  risk_factors: string[];
  analysis_confidence: number;
  processing_time_seconds: number;
}

interface ChangeDetectionProps {
  oldDocumentId: string;
  newDocumentId: string;
  onComparisonComplete?: (result: ChangeDetectionResult) => void;
}

const ChangeDetection: React.FC<ChangeDetectionProps> = ({
  oldDocumentId,
  newDocumentId,
  onComparisonComplete
}) => {
  const [result, setResult] = useState<ChangeDetectionResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [selectedSignificance, setSelectedSignificance] = useState<string>('all');
  const [showOnlyAttention, setShowOnlyAttention] = useState(false);

  // Mock data for demonstration
  const mockResult: ChangeDetectionResult = {
    comparison_summary: {
      old_document_id: oldDocumentId,
      new_document_id: newDocumentId,
      old_document_period: '2023-12-31',
      new_document_period: '2024-12-31',
      total_changes: 15,
      critical_changes: 2,
      high_significance_changes: 4,
      medium_significance_changes: 6,
      low_significance_changes: 3,
      balance_sheet_changes: 8,
      income_statement_changes: 5,
      cash_flow_changes: 2,
      metadata_changes: 0,
      major_changes_summary: [
        'Revenue increased by 25% to $1.2B',
        'Net income decreased by 15% due to higher expenses',
        'Cash position improved by 40%'
      ],
      analyst_attention_items: [
        'Significant increase in operating expenses',
        'Decline in profit margins'
      ],
      overall_change_magnitude: 'high',
      change_assessment: 'Significant changes detected that should be reviewed. 4 high-significance changes identified.'
    },
    line_item_changes: [
      {
        line_item_name: 'Total Revenue',
        category: 'income_statement',
        change_type: 'modification',
        significance_level: 'high',
        old_value: 960000000,
        new_value: 1200000000,
        absolute_change: 240000000,
        percentage_change: 25.0,
        description: 'Total Revenue increased from $960.0M to $1,200.0M (+25.0%)',
        requires_attention: true,
        confidence_score: 0.95
      },
      {
        line_item_name: 'Net Income',
        category: 'income_statement',
        change_type: 'modification',
        significance_level: 'high',
        old_value: 120000000,
        new_value: 102000000,
        absolute_change: -18000000,
        percentage_change: -15.0,
        description: 'Net Income decreased from $120.0M to $102.0M (-15.0%)',
        requires_attention: true,
        confidence_score: 0.92
      },
      {
        line_item_name: 'Cash And Cash Equivalents',
        category: 'balance_sheet',
        change_type: 'modification',
        significance_level: 'medium',
        old_value: 150000000,
        new_value: 210000000,
        absolute_change: 60000000,
        percentage_change: 40.0,
        description: 'Cash And Cash Equivalents increased from $150.0M to $210.0M (+40.0%)',
        requires_attention: false,
        confidence_score: 0.98
      }
    ],
    key_findings: [
      'Strong revenue growth of 25% indicates business expansion',
      'Declining profit margins suggest cost management challenges',
      'Improved cash position provides financial flexibility'
    ],
    recommendations: [
      'Investigate the causes of increased operating expenses',
      'Review cost structure and efficiency initiatives',
      'Monitor cash flow sustainability with growth'
    ],
    risk_factors: [
      'Margin compression may impact profitability',
      'High growth may strain operational capacity'
    ],
    analysis_confidence: 0.94,
    processing_time_seconds: 2.3
  };

  useEffect(() => {
    // Simulate loading and set mock data
    setLoading(true);
    setTimeout(() => {
      setResult(mockResult);
      setLoading(false);
      onComparisonComplete?.(mockResult);
    }, 1500);
  }, [oldDocumentId, newDocumentId]);

  const getSignificanceBadgeVariant = (level: string) => {
    switch (level) {
      case 'critical': return 'destructive';
      case 'high': return 'destructive';
      case 'medium': return 'default';
      case 'low': return 'secondary';
      default: return 'outline';
    }
  };

  const getChangeIcon = (changeType: string, percentageChange?: number) => {
    if (changeType === 'addition') return <Plus className="h-4 w-4 text-green-600" />;
    if (changeType === 'deletion') return <Minus className="h-4 w-4 text-red-600" />;
    if (percentageChange && percentageChange > 0) return <TrendingUp className="h-4 w-4 text-green-600" />;
    if (percentageChange && percentageChange < 0) return <TrendingDown className="h-4 w-4 text-red-600" />;
    return <Minus className="h-4 w-4 text-gray-400" />;
  };

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(value);
  };

  const formatPercentage = (value: number) => {
    return `${value > 0 ? '+' : ''}${value.toFixed(1)}%`;
  };

  const filteredChanges = result?.line_item_changes.filter(change => {
    if (selectedCategory !== 'all' && change.category !== selectedCategory) return false;
    if (selectedSignificance !== 'all' && change.significance_level !== selectedSignificance) return false;
    if (showOnlyAttention && !change.requires_attention) return false;
    return true;
  }) || [];

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <RefreshCw className="h-5 w-5 animate-spin" />
            Analyzing Changes...
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <Progress value={65} className="w-full" />
            <p className="text-sm text-muted-foreground">
              Comparing financial statements and detecting changes...
            </p>
          </div>
        </CardContent>
      </Card>
    );
  }

  if (error) {
    return (
      <Alert variant="destructive">
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>{error}</AlertDescription>
      </Alert>
    );
  }

  if (!result) {
    return (
      <Card>
        <CardContent className="pt-6">
          <p className="text-center text-muted-foreground">
            No comparison data available
          </p>
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-6">
      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Changes</CardTitle>
            <Eye className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{result.comparison_summary.total_changes}</div>
            <p className="text-xs text-muted-foreground">
              Across all statements
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Critical Changes</CardTitle>
            <AlertTriangle className="h-4 w-4 text-red-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">
              {result.comparison_summary.critical_changes}
            </div>
            <p className="text-xs text-muted-foreground">
              Require immediate attention
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">High Significance</CardTitle>
            <TrendingUp className="h-4 w-4 text-orange-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-orange-600">
              {result.comparison_summary.high_significance_changes}
            </div>
            <p className="text-xs text-muted-foreground">
              Should be reviewed
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Confidence Score</CardTitle>
            <Badge variant="outline">{(result.analysis_confidence * 100).toFixed(0)}%</Badge>
          </CardHeader>
          <CardContent>
            <Progress value={result.analysis_confidence * 100} className="w-full" />
            <p className="text-xs text-muted-foreground mt-2">
              Analysis reliability
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Assessment Alert */}
      <Alert className={
        result.comparison_summary.overall_change_magnitude === 'critical' ? 'border-red-200 bg-red-50' :
        result.comparison_summary.overall_change_magnitude === 'high' ? 'border-orange-200 bg-orange-50' :
        'border-blue-200 bg-blue-50'
      }>
        <AlertTriangle className="h-4 w-4" />
        <AlertDescription>
          <strong>Assessment:</strong> {result.comparison_summary.change_assessment}
        </AlertDescription>
      </Alert>

      {/* Main Content Tabs */}
      <Tabs defaultValue="changes" className="w-full">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="changes">Changes</TabsTrigger>
          <TabsTrigger value="summary">Summary</TabsTrigger>
          <TabsTrigger value="insights">Insights</TabsTrigger>
          <TabsTrigger value="comparison">Side-by-Side</TabsTrigger>
        </TabsList>

        <TabsContent value="changes" className="space-y-4">
          {/* Filters */}
          <Card>
            <CardHeader>
              <CardTitle className="text-lg">Change Filters</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex flex-wrap gap-4">
                <div className="flex items-center gap-2">
                  <Filter className="h-4 w-4" />
                  <Select value={selectedCategory} onValueChange={setSelectedCategory}>
                    <SelectTrigger className="w-[180px]">
                      <SelectValue placeholder="Category" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="all">All Categories</SelectItem>
                      <SelectItem value="balance_sheet">Balance Sheet</SelectItem>
                      <SelectItem value="income_statement">Income Statement</SelectItem>
                      <SelectItem value="cash_flow">Cash Flow</SelectItem>
                      <SelectItem value="metadata">Metadata</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <Select value={selectedSignificance} onValueChange={setSelectedSignificance}>
                  <SelectTrigger className="w-[180px]">
                    <SelectValue placeholder="Significance" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Levels</SelectItem>
                    <SelectItem value="critical">Critical</SelectItem>
                    <SelectItem value="high">High</SelectItem>
                    <SelectItem value="medium">Medium</SelectItem>
                    <SelectItem value="low">Low</SelectItem>
                  </SelectContent>
                </Select>

                <Button
                  variant={showOnlyAttention ? "default" : "outline"}
                  onClick={() => setShowOnlyAttention(!showOnlyAttention)}
                  className="flex items-center gap-2"
                >
                  <AlertTriangle className="h-4 w-4" />
                  Attention Only
                </Button>

                <Button variant="outline" className="flex items-center gap-2">
                  <Download className="h-4 w-4" />
                  Export Changes
                </Button>
              </div>
            </CardContent>
          </Card>

          {/* Changes Table */}
          <Card>
            <CardHeader>
              <CardTitle>Financial Line Item Changes</CardTitle>
              <p className="text-sm text-muted-foreground">
                Showing {filteredChanges.length} of {result.line_item_changes.length} changes
              </p>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Line Item</TableHead>
                    <TableHead>Category</TableHead>
                    <TableHead>Change</TableHead>
                    <TableHead>Old Value</TableHead>
                    <TableHead>New Value</TableHead>
                    <TableHead>% Change</TableHead>
                    <TableHead>Significance</TableHead>
                    <TableHead>Actions</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {filteredChanges.map((change, index) => (
                    <TableRow key={index}>
                      <TableCell className="font-medium">
                        <div className="flex items-center gap-2">
                          {getChangeIcon(change.change_type, change.percentage_change)}
                          {change.line_item_name}
                        </div>
                      </TableCell>
                      <TableCell>
                        <Badge variant="outline">
                          {change.category.replace('_', ' ')}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Badge variant={getSignificanceBadgeVariant(change.significance_level)}>
                          {change.change_type}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        {change.old_value ? formatCurrency(change.old_value) : '-'}
                      </TableCell>
                      <TableCell>
                        {change.new_value ? formatCurrency(change.new_value) : '-'}
                      </TableCell>
                      <TableCell>
                        {change.percentage_change ? (
                          <span className={
                            change.percentage_change > 0 ? 'text-green-600' : 'text-red-600'
                          }>
                            {formatPercentage(change.percentage_change)}
                          </span>
                        ) : '-'}
                      </TableCell>
                      <TableCell>
                        <Badge variant={getSignificanceBadgeVariant(change.significance_level)}>
                          {change.significance_level}
                        </Badge>
                      </TableCell>
                      <TableCell>
                        <Button variant="ghost" size="sm">
                          <Eye className="h-4 w-4" />
                        </Button>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="summary" className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Major Changes */}
            <Card>
              <CardHeader>
                <CardTitle>Major Changes</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {result.comparison_summary.major_changes_summary.map((change, index) => (
                    <div key={index} className="flex items-start gap-2">
                      <TrendingUp className="h-4 w-4 text-blue-500 mt-0.5" />
                      <p className="text-sm">{change}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Attention Items */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <AlertTriangle className="h-5 w-5 text-orange-500" />
                  Requires Attention
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {result.comparison_summary.analyst_attention_items.map((item, index) => (
                    <div key={index} className="flex items-start gap-2">
                      <AlertTriangle className="h-4 w-4 text-orange-500 mt-0.5" />
                      <p className="text-sm">{item}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Category Breakdown */}
          <Card>
            <CardHeader>
              <CardTitle>Changes by Category</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600">
                    {result.comparison_summary.balance_sheet_changes}
                  </div>
                  <p className="text-sm text-muted-foreground">Balance Sheet</p>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600">
                    {result.comparison_summary.income_statement_changes}
                  </div>
                  <p className="text-sm text-muted-foreground">Income Statement</p>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-purple-600">
                    {result.comparison_summary.cash_flow_changes}
                  </div>
                  <p className="text-sm text-muted-foreground">Cash Flow</p>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="insights" className="space-y-4">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Key Findings */}
            <Card>
              <CardHeader>
                <CardTitle>Key Findings</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {result.key_findings.map((finding, index) => (
                    <div key={index} className="flex items-start gap-2">
                      <div className="w-2 h-2 bg-blue-500 rounded-full mt-2" />
                      <p className="text-sm">{finding}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Recommendations */}
            <Card>
              <CardHeader>
                <CardTitle>Recommendations</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {result.recommendations.map((recommendation, index) => (
                    <div key={index} className="flex items-start gap-2">
                      <div className="w-2 h-2 bg-green-500 rounded-full mt-2" />
                      <p className="text-sm">{recommendation}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Risk Factors */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <AlertTriangle className="h-5 w-5 text-red-500" />
                Risk Factors
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {result.risk_factors.map((risk, index) => (
                  <div key={index} className="flex items-start gap-2">
                    <AlertTriangle className="h-4 w-4 text-red-500 mt-0.5" />
                    <p className="text-sm">{risk}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="comparison" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Side-by-Side Comparison</CardTitle>
              <p className="text-sm text-muted-foreground">
                Compare documents side by side with highlighted changes
              </p>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div>
                  <h3 className="font-semibold mb-3">
                    Previous Period ({result.comparison_summary.old_document_period})
                  </h3>
                  <div className="border rounded-lg p-4 bg-gray-50">
                    <p className="text-sm text-muted-foreground">
                      Document comparison view would be implemented here with
                      highlighted sections showing changes between periods.
                    </p>
                  </div>
                </div>
                <div>
                  <h3 className="font-semibold mb-3">
                    Current Period ({result.comparison_summary.new_document_period})
                  </h3>
                  <div className="border rounded-lg p-4 bg-gray-50">
                    <p className="text-sm text-muted-foreground">
                      This would show the newer document with changes highlighted
                      in different colors based on significance level.
                    </p>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
};

export default ChangeDetection;