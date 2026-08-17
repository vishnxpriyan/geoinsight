import React from 'react';

interface StatusBadgeProps {
  status: 'Good' | 'Moderate' | 'Service Shadow' | 'Valid' | 'Warning' | 'Error' | 'Loaded' | 'Not provided' | 'Ready' | string;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status }) => {
  const getBadgeStyle = () => {
    switch (status) {
      case 'Good':
      case 'Valid':
      case 'Loaded':
      case 'Ready':
        return 'bg-emerald-500/10 text-emerald-400 border-emerald-500/30';
      case 'Moderate':
      case 'Warning':
        return 'bg-amber-500/10 text-amber-400 border-amber-500/30';
      case 'Service Shadow':
      case 'Error':
        return 'bg-rose-500/10 text-rose-400 border-rose-500/30 font-semibold';
      case 'Not provided':
      case 'Not trained':
        return 'bg-slate-800 text-slate-400 border-slate-700';
      default:
        return 'bg-blue-500/10 text-blue-400 border-blue-500/30';
    }
  };

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${getBadgeStyle()}`}>
      <span className="w-1.5 h-1.5 mr-1.5 rounded-full bg-current" />
      {status}
    </span>
  );
};
