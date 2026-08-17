import React from 'react';
import { LucideIcon } from 'lucide-react';

interface MetricCardProps {
  title: string;
  value: string | number | null | undefined;
  subtitle?: string;
  icon?: LucideIcon;
  trend?: string;
  colorScheme?: 'blue' | 'emerald' | 'amber' | 'rose' | 'slate';
}

export const MetricCard: React.FC<MetricCardProps> = ({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  colorScheme = 'blue',
}) => {
  const displayVal = value !== null && value !== undefined && value !== '' ? value : '--';

  const colorStyles = {
    blue: 'from-blue-500/10 to-indigo-500/5 border-blue-500/20 text-blue-400',
    emerald: 'from-emerald-500/10 to-teal-500/5 border-emerald-500/20 text-emerald-400',
    amber: 'from-amber-500/10 to-orange-500/5 border-amber-500/20 text-amber-400',
    rose: 'from-rose-500/10 to-red-500/5 border-rose-500/20 text-rose-400',
    slate: 'from-slate-800/40 to-slate-900/40 border-slate-700/40 text-slate-400',
  }[colorScheme];

  return (
    <div className={`p-5 rounded-xl bg-gradient-to-br border backdrop-blur-sm transition-all hover:border-slate-700 ${colorStyles}`}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">{title}</span>
        {Icon && <Icon className="h-5 w-5 opacity-80" />}
      </div>
      <div className="mt-3 flex items-baseline justify-between">
        <span className="text-2xl sm:text-3xl font-extrabold tracking-tight text-white font-mono">
          {displayVal}
        </span>
        {trend && (
          <span className="text-xs font-medium text-slate-400 bg-slate-800/80 px-2 py-0.5 rounded">
            {trend}
          </span>
        )}
      </div>
      {subtitle && <p className="mt-1 text-xs text-slate-400">{subtitle}</p>}
    </div>
  );
};
