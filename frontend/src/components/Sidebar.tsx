import React from 'react';
import { useApp } from '../context/AppContext';
import {
  MapPin, Database, CheckCircle2, Grid, Gauge, AlertTriangle,
  Users, BrainCircuit, Sparkles, Navigation, GitCompare, FileText, Info
} from 'lucide-react';

export const Sidebar: React.FC = () => {
  const {
    currentPage, setCurrentPage, studyArea, osmStatus,
    gridSummary, accessibility, shadowSummary, population,
    recommendations, mlResult
  } = useApp();

  const steps = [
    { id: 'location', label: '1. Study Area Boundary', icon: MapPin, done: !!studyArea },
    { id: 'data_sources', label: '2. Live OSM & Datasets', icon: Database, done: !!osmStatus?.is_loaded },
    { id: 'data_validation', label: '3. Data Quality Validator', icon: CheckCircle2, done: !!osmStatus?.is_loaded },
    { id: 'location_grid', label: '4. Spatial Grid Setup', icon: Grid, done: !!gridSummary },
    { id: 'accessibility', label: '5. Accessibility Scoring', icon: Gauge, done: !!accessibility },
    { id: 'population', label: '6. Population Allocation', icon: Users, done: !!population },
    { id: 'shadows', label: '7. Service Shadow Detection', icon: AlertTriangle, done: !!shadowSummary },
    { id: 'explainability', label: '8. Explainable Deficit (XAI)', icon: Sparkles, done: !!shadowSummary },
    { id: 'recommendations', label: '9. Candidate Site Rankings', icon: Navigation, done: !!recommendations },
    { id: 'scenario', label: '10. What-If Simulation', icon: GitCompare, done: !!accessibility },
    { id: 'ml', label: '11. Machine Learning Models', icon: BrainCircuit, done: !!mlResult },
    { id: 'interactive_map', label: 'GIS Map Workspace', icon: Grid, done: false },
    { id: 'reports', label: 'Downloads & Executive Report', icon: FileText, done: false },
    { id: 'about', label: 'Academic Methodology', icon: Info, done: false },
  ];

  return (
    <aside className="w-64 bg-slate-900/60 border-r border-slate-800/80 min-h-[calc(100vh-4rem)] p-4 flex flex-col justify-between hidden md:flex">
      <div>
        <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-3 px-2">
          Analysis Pipeline
        </div>
        <nav className="space-y-1">
          {steps.map((step) => {
            const Icon = step.icon;
            const active = currentPage === step.id;
            return (
              <button
                key={step.id}
                onClick={() => setCurrentPage(step.id)}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-xs font-medium transition-all ${
                  active
                    ? 'bg-blue-600/20 text-cyan-300 border border-blue-500/40 shadow-sm shadow-blue-500/10'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/50'
                }`}
              >
                <div className="flex items-center space-x-2.5 truncate">
                  <Icon className={`h-4 w-4 shrink-0 ${active ? 'text-cyan-400' : 'text-slate-500'}`} />
                  <span className="truncate">{step.label}</span>
                </div>
                {step.done && (
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 shrink-0" />
                )}
              </button>
            );
          })}
        </nav>
      </div>

      {/* Footer Info Box */}
      <div className="mt-6 p-3 rounded-lg bg-slate-950/70 border border-slate-800/80 text-[11px] text-slate-400 space-y-1">
        <div className="font-semibold text-slate-300 flex items-center justify-between">
          <span>System Status</span>
          <span className="text-[10px] text-emerald-400 bg-emerald-950/80 px-1.5 py-0.5 rounded border border-emerald-800/50">
            Real Data
          </span>
        </div>
        <p className="text-[10px] text-slate-500">
          Pure OSMnx & GeoPandas computation. Zero synthetic coordinates.
        </p>
      </div>
    </aside>
  );
};
