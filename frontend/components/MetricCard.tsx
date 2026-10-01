import React from 'react';

interface MetricCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  change?: string;
  isPositive?: boolean;
  icon?: React.ReactNode;
  badge?: string;
  badgeType?: 'default' | 'danger' | 'warning' | 'success';
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  subtitle,
  change,
  isPositive,
  icon,
  badge,
  badgeType = 'default'
}) => {
  return (
    <div className="bg-white rounded-xl border border-slate-200/80 p-5 shadow-sm hover:shadow transition-shadow">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{title}</span>
        {icon && <div className="p-2 bg-slate-50 rounded-lg text-slate-600">{icon}</div>}
      </div>
      <div className="mt-2 flex items-baseline gap-2">
        <span className="text-2xl font-bold tracking-tight text-slate-900">{value}</span>
        {badge && (
          <span className={`text-[11px] px-2 py-0.5 rounded font-medium ${
            badgeType === 'danger' ? 'bg-red-50 text-red-700' :
            badgeType === 'warning' ? 'bg-amber-50 text-amber-700' :
            badgeType === 'success' ? 'bg-emerald-50 text-emerald-700' :
            'bg-slate-100 text-slate-600'
          }`}>
            {badge}
          </span>
        )}
      </div>
      {(subtitle || change) && (
        <div className="mt-2 flex items-center gap-1.5 text-xs text-slate-500">
          {change && (
            <span className={`font-medium ${isPositive ? 'text-emerald-600' : 'text-red-600'}`}>
              {change}
            </span>
          )}
          {subtitle && <span>{subtitle}</span>}
        </div>
      )}
    </div>
  );
};
