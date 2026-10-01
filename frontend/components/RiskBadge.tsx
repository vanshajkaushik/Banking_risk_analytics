import React from 'react';

interface RiskBadgeProps {
  category: string;
  score?: number;
  size?: 'sm' | 'md' | 'lg';
}

export const RiskBadge: React.FC<RiskBadgeProps> = ({ category, score, size = 'md' }) => {
  const cat = (category || 'LOW RISK').toUpperCase();
  
  let colorClasses = 'bg-emerald-50 text-emerald-700 border-emerald-200';
  let dotColor = 'bg-emerald-500';

  if (cat.includes('MEDIUM')) {
    colorClasses = 'bg-amber-50 text-amber-700 border-amber-200';
    dotColor = 'bg-amber-500';
  } else if (cat.includes('CRITICAL')) {
    colorClasses = 'bg-red-50 text-red-700 border-red-200 font-semibold';
    dotColor = 'bg-red-500 animate-pulse';
  } else if (cat.includes('HIGH')) {
    colorClasses = 'bg-orange-50 text-orange-700 border-orange-200';
    dotColor = 'bg-orange-500';
  }

  const sizeClasses = {
    sm: 'text-xs px-2 py-0.5',
    md: 'text-xs px-2.5 py-1',
    lg: 'text-sm px-3 py-1.5'
  }[size];

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border ${colorClasses} ${sizeClasses}`}>
      <span className={`w-1.5 h-1.5 rounded-full ${dotColor}`} />
      <span>{cat}</span>
      {score !== undefined && (
        <span className="opacity-75 font-mono text-[11px] ml-0.5">({Number(score).toFixed(1)})</span>
      )}
    </span>
  );
};
