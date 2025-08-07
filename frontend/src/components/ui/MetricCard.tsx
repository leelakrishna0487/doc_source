import React from 'react'

export interface MetricCardProps {
  label: string
  value: string | number
  icon?: React.ReactNode
  className?: string
}

export const MetricCard: React.FC<MetricCardProps> = ({
  label,
  value,
  icon,
  className,
}) => (
  <div
    className={`bg-card border border-border rounded-lg p-4 flex items-center space-x-4 shadow-sm ${className ?? ''}`}
  >
    {icon && <div className="text-2xl text-accent">{icon}</div>}
    <div>
      <div className="text-lg font-semibold">{value}</div>
      <div className="text-xs text-muted-foreground">{label}</div>
    </div>
  </div>
)
