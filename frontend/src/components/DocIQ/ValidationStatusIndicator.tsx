import React from 'react'
import { Card, CardContent } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { 
  IconCheck, 
  IconX, 
  IconAlertTriangle, 
  IconShield,
  IconTrendingUp
} from '@tabler/icons-react'

interface ValidationStatusIndicatorProps {
  validationPassed: boolean
  confidenceScore?: number
  criticalIssues: number
  errorIssues: number
  warningIssues: number
  validationErrors: string[]
  validationWarnings: string[]
}

const ValidationStatusIndicator: React.FC<ValidationStatusIndicatorProps> = ({
  validationPassed,
  confidenceScore,
  criticalIssues,
  errorIssues,
  warningIssues,
  validationErrors,
  validationWarnings
}) => {
  const getValidationBadge = () => {
    if (criticalIssues > 0 || errorIssues > 0) {
      return (
        <Badge variant="destructive" className="flex items-center space-x-1">
          <IconX className="w-3 h-3" />
          <span>Validation Failed</span>
        </Badge>
      )
    } else if (warningIssues > 0) {
      return (
        <Badge variant="secondary" className="flex items-center space-x-1 bg-yellow-100 text-yellow-800">
          <IconAlertTriangle className="w-3 h-3" />
          <span>Validation Passed (Warnings)</span>
        </Badge>
      )
    } else {
      return (
        <Badge variant="default" className="flex items-center space-x-1 bg-green-100 text-green-800">
          <IconCheck className="w-3 h-3" />
          <span>Validation Passed</span>
        </Badge>
      )
    }
  }

  const getConfidenceColor = (score?: number) => {
    if (!score) return 'bg-gray-200'
    if (score >= 0.9) return 'bg-green-500'
    if (score >= 0.7) return 'bg-yellow-500'
    return 'bg-red-500'
  }

  const getConfidenceLabel = (score?: number) => {
    if (!score) return 'Unknown'
    if (score >= 0.9) return 'High'
    if (score >= 0.7) return 'Medium'
    return 'Low'
  }

  return (
    <div className="space-y-4">
      {/* Status Overview */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          {getValidationBadge()}
          
          {confidenceScore !== undefined && (
            <div className="flex items-center space-x-2">
              <IconTrendingUp className="h-4 w-4 text-muted-foreground" />
              <span className="text-sm text-muted-foreground">Confidence:</span>
              <Badge variant="outline" className={`${getConfidenceColor(confidenceScore)} text-white`}>
                {getConfidenceLabel(confidenceScore)} ({Math.round(confidenceScore * 100)}%)
              </Badge>
            </div>
          )}
        </div>
        
        <div className="flex items-center space-x-4 text-sm">
          {criticalIssues > 0 && (
            <div className="flex items-center space-x-1 text-red-600">
              <IconX className="w-4 h-4" />
              <span>{criticalIssues} Critical</span>
            </div>
          )}
          
          {errorIssues > 0 && (
            <div className="flex items-center space-x-1 text-red-600">
              <IconX className="w-4 h-4" />
              <span>{errorIssues} Errors</span>
            </div>
          )}
          
          {warningIssues > 0 && (
            <div className="flex items-center space-x-1 text-yellow-600">
              <IconAlertTriangle className="w-4 h-4" />
              <span>{warningIssues} Warnings</span>
            </div>
          )}
          
          {criticalIssues === 0 && errorIssues === 0 && warningIssues === 0 && (
            <div className="flex items-center space-x-1 text-green-600">
              <IconShield className="w-4 h-4" />
              <span>No Issues</span>
            </div>
          )}
        </div>
      </div>

      {/* Confidence Score Progress Bar */}
      {confidenceScore !== undefined && (
        <div className="space-y-2">
          <div className="flex items-center justify-between text-sm">
            <span className="text-muted-foreground">Data Quality Score</span>
            <span className="font-medium">{Math.round(confidenceScore * 100)}%</span>
          </div>
          <Progress 
            value={confidenceScore * 100} 
            className="h-2"
          />
        </div>
      )}

      {/* Validation Errors */}
      {validationErrors.length > 0 && (
        <Alert variant="destructive">
          <IconX className="h-4 w-4" />
          <AlertDescription>
            <div className="space-y-1">
              <p className="font-medium">Validation Errors:</p>
              <ul className="list-disc list-inside space-y-1 text-sm">
                {validationErrors.slice(0, 3).map((error, index) => (
                  <li key={index}>{error}</li>
                ))}
                {validationErrors.length > 3 && (
                  <li className="text-muted-foreground">
                    ... and {validationErrors.length - 3} more errors
                  </li>
                )}
              </ul>
            </div>
          </AlertDescription>
        </Alert>
      )}

      {/* Validation Warnings */}
      {validationWarnings.length > 0 && validationErrors.length === 0 && (
        <Alert>
          <IconAlertTriangle className="h-4 w-4" />
          <AlertDescription>
            <div className="space-y-1">
              <p className="font-medium">Validation Warnings:</p>
              <ul className="list-disc list-inside space-y-1 text-sm">
                {validationWarnings.slice(0, 3).map((warning, index) => (
                  <li key={index}>{warning}</li>
                ))}
                {validationWarnings.length > 3 && (
                  <li className="text-muted-foreground">
                    ... and {validationWarnings.length - 3} more warnings
                  </li>
                )}
              </ul>
            </div>
          </AlertDescription>
        </Alert>
      )}
    </div>
  )
}

export default ValidationStatusIndicator