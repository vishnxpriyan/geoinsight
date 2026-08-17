import React from 'react';

export const Legend: React.FC = () => {
  return (
    <div className="bg-slate-900/90 backdrop-blur-md p-3.5 rounded-xl border border-slate-800 shadow-xl text-xs space-y-2.5 max-w-[220px]">
      <div className="font-bold text-slate-200 uppercase tracking-wider text-[10px]">
        Accessibility Tiers
      </div>
      <div className="space-y-1.5">
        <div className="flex items-center space-x-2">
          <span className="w-3.5 h-3.5 rounded bg-emerald-500/80 border border-emerald-400 shrink-0" />
          <span className="text-slate-300">Good Accessibility (&le;60% limit)</span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="w-3.5 h-3.5 rounded bg-amber-500/80 border border-amber-400 shrink-0" />
          <span className="text-slate-300">Moderate (60-100% limit)</span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="w-3.5 h-3.5 rounded bg-rose-500/85 border border-rose-400 shrink-0" />
          <span className="text-slate-200 font-semibold">Service Shadow (&gt;limit)</span>
        </div>
      </div>
      <div className="border-t border-slate-800 pt-2 space-y-1.5">
        <div className="font-bold text-slate-400 uppercase tracking-wider text-[10px]">
          OSM Facilities
        </div>
        <div className="flex items-center space-x-2">
          <span className="w-2.5 h-2.5 rounded-full bg-red-400 ring-2 ring-red-400/30 shrink-0" />
          <span className="text-slate-400">Hospital / Clinic</span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="w-2.5 h-2.5 rounded-full bg-blue-400 ring-2 ring-blue-400/30 shrink-0" />
          <span className="text-slate-400">School / College</span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="w-2.5 h-2.5 rounded-full bg-amber-400 ring-2 ring-amber-400/30 shrink-0" />
          <span className="text-slate-400">Bus / Transit Stop</span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="w-3 h-3 rounded-full bg-cyan-400 border-2 border-white ring-2 ring-cyan-400/40 shrink-0" />
          <span className="text-cyan-300 font-medium">Candidate Site</span>
        </div>
      </div>
    </div>
  );
};
