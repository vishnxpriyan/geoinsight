import React, { useEffect, useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { StatusBadge } from '../components/StatusBadge';
import { LoadingState } from '../components/LoadingState';
import {
  CheckCircle2, AlertTriangle, XCircle, ShieldCheck,
  RefreshCw, FileText, Database, Layers
} from 'lucide-react';

export const DataValidation: React.FC = () => {
  const { studyArea } = useApp();
  const [loading, setLoading] = useState(false);
  const [reports, setReports] = useState<Record<string, any>>({});

  const runFullValidation = async () => {
    try {
      setLoading(true);
      const res = await api.validateAllDatasets();
      setReports(res.reports || {});
    } catch (e) {
      console.error('Validation check failed', e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runFullValidation();
  }, [studyArea]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-400 uppercase tracking-wider">
            <ShieldCheck className="h-3.5 w-3.5" />
            <span>Step 3 of 10</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
            Data Quality &amp; Geometric Validation
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Strict verification of geometry topology, coordinate bounds, CRS definitions, null values, and duplicate records.
          </p>
        </div>

        <button
          onClick={runFullValidation}
          disabled={loading}
          className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-semibold flex items-center space-x-2 transition"
        >
          <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
          <span>RE-VALIDATE ALL DATASETS</span>
        </button>
      </div>

      {loading ? (
        <LoadingState title="Running Geospatial Quality Checks..." />
      ) : Object.keys(reports).length === 0 ? (
        <div className="p-10 text-center rounded-2xl bg-slate-900/40 border border-slate-800 text-xs text-slate-400">
          No datasets currently loaded to validate. Select a study area or upload a dataset first.
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Object.entries(reports).map(([name, rep]: [string, any]) => (
            <div key={name} className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-3 backdrop-blur-sm">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-200">
                  {name.replace(/_/g, ' ')}
                </span>
                <StatusBadge status={rep.is_valid ? 'Valid' : rep.warnings?.length > 0 ? 'Warning' : 'Error'} />
              </div>

              <div className="grid grid-cols-2 gap-2 text-xs font-mono bg-slate-950/70 p-3 rounded-xl border border-slate-800/80">
                <div>
                  <span className="text-slate-500">Records:</span>{' '}
                  <span className="text-slate-200">{rep.records}</span>
                </div>
                <div>
                  <span className="text-slate-500">Null Cells:</span>{' '}
                  <span className={rep.null_count > 0 ? 'text-amber-400' : 'text-slate-200'}>{rep.null_count}</span>
                </div>
                <div>
                  <span className="text-slate-500">Duplicates:</span>{' '}
                  <span className={rep.duplicate_count > 0 ? 'text-amber-400' : 'text-slate-200'}>{rep.duplicate_count}</span>
                </div>
                <div>
                  <span className="text-slate-500">CRS:</span>{' '}
                  <span className="text-cyan-400 truncate block">{rep.crs || 'N/A'}</span>
                </div>
              </div>

              {/* Messages & Warnings */}
              {rep.messages && rep.messages.length > 0 && (
                <div className="space-y-1">
                  {rep.messages.map((m: string, idx: number) => (
                    <div key={idx} className="flex items-start space-x-1.5 text-[11px] text-rose-400">
                      <XCircle className="h-3.5 w-3.5 shrink-0 mt-0.5" />
                      <span>{m}</span>
                    </div>
                  ))}
                </div>
              )}

              {rep.warnings && rep.warnings.length > 0 && (
                <div className="space-y-1">
                  {rep.warnings.map((w: string, idx: number) => (
                    <div key={idx} className="flex items-start space-x-1.5 text-[11px] text-amber-400">
                      <AlertTriangle className="h-3.5 w-3.5 shrink-0 mt-0.5" />
                      <span>{w}</span>
                    </div>
                  ))}
                </div>
              )}

              {rep.is_valid && (!rep.warnings || rep.warnings.length === 0) && (
                <div className="flex items-center space-x-1.5 text-[11px] text-emerald-400 font-medium pt-1">
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  <span>Geometry and attributes satisfy all spatial integrity constraints.</span>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
