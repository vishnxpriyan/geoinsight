import React from 'react';
import { Loader2 } from 'lucide-react';

interface LoadingStateProps {
  title?: string;
  subtitle?: string;
  step?: string;
}

export const LoadingState: React.FC<LoadingStateProps> = ({
  title = 'Processing Geospatial Computation...',
  subtitle = 'Executing spatial indexing, network routing, or machine learning...',
  step,
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-12 text-center bg-slate-900/40 rounded-2xl border border-slate-800/80">
      <div className="relative">
        <div className="w-14 h-14 rounded-full bg-blue-500/10 border border-blue-500/30 flex items-center justify-center animate-pulse">
          <Loader2 className="h-7 w-7 text-cyan-400 animate-spin" />
        </div>
      </div>
      <h3 className="mt-4 text-base font-bold text-slate-100">{title}</h3>
      <p className="mt-1 text-xs text-slate-400 max-w-md">{subtitle}</p>
      {step && (
        <div className="mt-4 px-3 py-1 rounded-full bg-slate-800 border border-slate-700 text-xs font-mono text-cyan-300">
          Current Step: {step}
        </div>
      )}
    </div>
  );
};
