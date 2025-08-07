/**
 * DocIQ™ Change Summary Dashboard
 * 
 * Provides a high-level overview of changes with metrics, trends,
 * and quick access to detailed analysis.
 */

import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Separator } from '@/components/ui/separator';
import { 
  TrendingUp, 
  TrendingDown, 
  AlertTriangle, 
  Eye, 
  BarChart3,
  PieChart,
  Activity,
  Clock
} from 'lucide-react';

interface ChangeSummaryProps {
  summary: {
    total_changes: number;
    critical_changes: number;
    high_significance_changes: number;
    medium_significance_changes: number;
    low_significance_changes: number;
    balance_sheet_changes: number;
    income_statement_changes: number;
    cash_flow_changes: number;
    overall_change_magnitude: 'critical' | 'high' | 'medium' | 'low';
    change_assessment: string;
    major_changes_summary: string[];
    analyst_attention_items: string[];
  };
  analysisConfidence: number;
  processingTime: number;
  onViewDetails: () => void;
  onViewComparison: () => void;
}

const ChangeSummaryDashboard: React.FC<ChangeSummaryProps> = ({
  summary,
  analysisConfidence,
  processingTime,
  onViewDetails,
  onViewComparison
}) => {
  const getMagnitudeColor = (magnitude: string) => {
    switch (magnitude) {
      case 'critical': return 'text-red-600 bg-red-50 border-red-200';
      case 'high': return 'text-orange-600 bg-orange-50 border-orange-200';
      case 'medium': return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'low': return 'text-green-600 bg-green-50 border-green-200';
      default: return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const getMagnitudeIcon = (magnitude: string) => {
    switch (magnitude) {
      case 'critical':
      case 'high':
        return <AlertTriangle className="h-5 w-5" />;
      case 'medium':
        return <Activity className="h-5 w-5" />;
      case 'low':
        return <TrendingUp className="h-5 w-5" />;
      default:
        return <BarChart3 className="h-5 w-5" />;
    }
  };

  const getSignificanceDistribution = () => {
    const total = summary.total_changes;
    if (total === 0) return [];

    return [
      { 
        level: 'Critical', 
        count: summary.critical_changes, 
        percentage: (summary.critical_changes / total) * 100,
        color: 'bg-red-500'
      },
      { 
        level: 'High', 
        count: summary.high_significance_changes, 
        percentage: (summary.high_significance_changes / total) * 100,
        color: 'bg-orange-500'
      },
      { 
        level: 'Medium', 
        count: summary.medium_significance_changes, 
        percentage: (summary.medium_significance_changes / total) * 100,
        color: 'bg-yellow-500'
      },
      { 
        level: 'Low', 
        count: summary.low_significance_changes, 
        percentage: (summary.low_significance_changes / total) * 100,
        color: 'bg-green-500'
      }
    ].filter(item => item.count > 0);
  };

  const getCategoryDistribution = () => {
    const total = summary.balance_sheet_changes + summary.income_statement_changes + summary.cash_flow_changes;
    if (total === 0) return [];

    return [
      {
        category: 'Balance Sheet',
        count: summary.balance_sheet_changes,
        percentage: (summary.balance_sheet_changes / total) * 100,
        color: 'bg-blue-500'
      },
      {
        category: 'Income Statement',
        count: summary.income_statement_changes,
        percentage: (summary.income_statement_changes / total) * 100,
        color: 'bg-green-500'
      },
      {
        category: 'Cash Flow',
        count: summary.cash_flow_changes,
        percentage: (summary.cash_flow_changes / total) * 100,
        color: 'bg-purple-500'
      }
    ].filter(item => item.count > 0);
  };

  return (
    <div className="space-y-6">
      {/* Overall Assessment */}
      <Card className={`border-2 ${getMagnitudeColor(summary.overall_change_magnitude)}`}>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            {getMagnitudeIcon(summary.overall_change_magnitude)}
            Change Assessment
            <Badge variant="outline" className="ml-auto">
              {summary.overall_change_magnitude.toUpperCase()}
            </Badge>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm mb-4">{summary.change_assessment}</p>
          <div className="flex gap-2">
            <Button onClick={onViewDetails} className="flex items-center gap-2">
              <Eye className="h-4 w-4" />
              View Details
            </Button>
            <Button variant="outline" onClick={onViewComparison} className="flex items-center gap-2">
              <BarChart3 className="h-4 w-4" />
              Side-by-Side
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Changes</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{summary.total_changes}</div>
            <p className="text-xs text-muted-foreground">
              Detected across all statements
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">High Priority</CardTitle>
            <AlertTriangle className="h-4 w-4 text-red-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-red-600">
              {summary.critical_changes + summary.high_significance_changes}
            </div>
            <p className="text-xs text-muted-foreground">
              Critical + High significance
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Analysis Quality</CardTitle>
            <Badge variant="outline">{(analysisConfidence * 100).toFixed(0)}%</Badge>
          </CardHeader>
          <CardContent>
            <Progress value={analysisConfidence * 100} className="w-full" />
            <p className="text-xs text-muted-foreground mt-2">
              Confidence score
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Processing Time</CardTitle>
            <Clock className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{processingTime.toFixed(1)}s</div>
            <p className="text-xs text-muted-foreground">
              Analysis duration
            </p>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Significance Distribution */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <PieChart className="h-5 w-5" />
              Changes by Significance
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {getSignificanceDistribution().map((item, index) => (
                <div key={index} className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-sm font-medium">{item.level}</span>
                    <span className="text-sm text-muted-foreground">
                      {item.count} ({item.percentage.toFixed(1)}%)
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div 
                      className={`${item.color} h-2 rounded-full transition-all duration-300`}
                      style={{ width: `${item.percentage}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Category Distribution */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <BarChart3 className="h-5 w-5" />
              Changes by Statement
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {getCategoryDistribution().map((item, index) => (
                <div key={index} className="space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="text-sm font-medium">{item.category}</span>
                    <span className="text-sm text-muted-foreground">
                      {item.count} ({item.percentage.toFixed(1)}%)
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div 
                      className={`${item.color} h-2 rounded-full transition-all duration-300`}
                      style={{ width: `${item.percentage}%` }}
                    />
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Major Changes & Attention Items */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-blue-500" />
              Major Changes
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {summary.major_changes_summary.length > 0 ? (
                summary.major_changes_summary.map((change, index) => (
                  <div key={index} className="flex items-start gap-2">
                    <div className="w-2 h-2 bg-blue-500 rounded-full mt-2 flex-shrink-0" />
                    <p className="text-sm">{change}</p>
                  </div>
                ))
              ) : (
                <p className="text-sm text-muted-foreground">No major changes identified</p>
              )}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertTriangle className="h-5 w-5 text-orange-500" />
              Requires Attention
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {summary.analyst_attention_items.length > 0 ? (
                summary.analyst_attention_items.map((item, index) => (
                  <div key={index} className="flex items-start gap-2">
                    <AlertTriangle className="h-4 w-4 text-orange-500 mt-0.5 flex-shrink-0" />
                    <p className="text-sm">{item}</p>
                  </div>
                ))
              ) : (
                <p className="text-sm text-muted-foreground">No items require immediate attention</p>
              )}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Quick Actions */}
      <Card>
        <CardHeader>
          <CardTitle>Quick Actions</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-2">
            <Button variant="outline" size="sm" className="flex items-center gap-2">
              <AlertTriangle className="h-4 w-4" />
              View Critical Changes
            </Button>
            <Button variant="outline" size="sm" className="flex items-center gap-2">
              <TrendingUp className="h-4 w-4" />
              Revenue Analysis
            </Button>
            <Button variant="outline" size="sm" className="flex items-center gap-2">
              <TrendingDown className="h-4 w-4" />
              Profitability Changes
            </Button>
            <Button variant="outline" size="sm" className="flex items-center gap-2">
              <BarChart3 className="h-4 w-4" />
              Balance Sheet Review
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default ChangeSummaryDashboard;