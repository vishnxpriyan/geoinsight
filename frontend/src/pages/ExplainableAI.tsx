import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { StatusBadge } from '../components/StatusBadge';
import { LoadingState } from '../components/LoadingState';
import { ErrorState } from '../components/ErrorState';
import {
  Sparkles, CheckCircle2, AlertTriangle, HelpCircle,
  BrainCircuit, ShieldAlert, ArrowRight, Layers
} from 'lucide-react';

export const ExplainableAI: React.FC = () => {
  const { gridSummary, selectedGridId, setSelectedGridId, shadowSummary } = useApp();
  const [gridId, setGridId] = useState<string>(selectedGridId || 'GRID_0001');
  const [explanation, setExplanation] = useState<any | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const availableGridIds =
    shadowSummary?.grid_geojson?.features?.map((f: any) => f.properties?.grid_id) ||
    gridSummary?.grid_geojson?.features?.map((f: any) => f.properties?.grid_id) || [];

  const handleFetchExplanation = async (idToFetch: string) => {
    if (!idToFetch) return;
    try {
      setLoading(true);
      setError(null);
      const res = await api.explainGridCell(idToFetch);
      setExplanation(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Failed to explain grid cell.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedGridId) {
      setGridId(selectedGridId);
      handleFetchExplanation(selectedGridId);
    } else if (availableGridIds.length > 0) {
      const firstId = availableGridIds[0];
      setGridId(firstId);
      handleFetchExplanation(firstId);
    }
  }, [selectedGridId]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-400 uppercase tracking-wider">
          <Sparkles className="h-3.5 w-3.5" />
          <span>Step 8 of 10</span>
        </div>
        <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
          Explainable AI &amp; Spatial Deficit Diagnostic
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Inspect individual grid cells to examine why an area was classified as Good, Moderate, or Service Shadow,
          distinguishing deterministic GIS rules from ML feature importances.
        </p>
      </div>

      {/* Grid Selector Bar */}
      <div className="p-4 rounded-2xl bg-slate-900/70 border border-slate-800 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="flex items-center space-x-3 w-full sm:w-auto">
          <label className="text-xs font-bold text-slate-300 shrink-0">Select Grid Cell:</label>
          {availableGridIds.length > 0 ? (
            <select
              value={gridId}
              onChange={(e) => {
                setGridId(e.target.value);
                setSelectedGridId(e.target.value);
                handleFetchExplanation(e.target.value);
              }}
              className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-cyan-300 font-mono focus:outline-none focus:border-blue-500"
            >
              {availableGridIds.slice(0, 100).map((id: string) => (
                <option key={id} value={id}>{id}</option>
              ))}
            </select>
          ) : (
            <span className="text-xs text-slate-500 italic">No grid generated yet.</span>
          )}
        </div>

        {explanation && (
          <div className="flex items-center space-x-3">
            <span className="text-xs text-slate-400">Classification:</span>
            <StatusBadge status={explanation.rule_based_gis_explanation?.classification || 'Unknown'} />
          </div>
        )}
      </div>

      {error && <ErrorState message={error} onRetry={() => handleFetchExplanation(gridId)} />}

      {loading ? (
        <LoadingState title="Generating Spatial Diagnostic Report..." />
      ) : explanation ? (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Rule-Based GIS Explanation Card */}
          <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center space-x-2">
                <ShieldAlert className="h-4 w-4 text-cyan-400" />
                <h3 className="text-sm font-bold text-slate-100">Rule-Based GIS Spatial Explanation</h3>
              </div>
              <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-blue-950 text-blue-300 border border-blue-800">
                Deterministic
              </span>
            </div>

            <p className="text-xs text-slate-300 bg-slate-950/70 p-3 rounded-xl border border-slate-800/80 leading-relaxed">
              &ldquo;{explanation.rule_based_gis_explanation?.summary}&rdquo;
            </p>

            <div className="space-y-2.5">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Contributing Spatial Factors:
              </span>
              <div className="space-y-2">
                {explanation.rule_based_gis_explanation?.factors?.map((f: any, i: number) => (
                  <div
                    key={i}
                    className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-start justify-between gap-3 text-xs"
                  >
                    <div className="space-y-0.5">
                      <span className="font-semibold text-slate-200">{f.factor}</span>
                      <p className="text-[11px] text-slate-400">{f.impact}</p>
                    </div>
                    <div className="text-right shrink-0">
                      <span className="font-mono text-cyan-400 font-bold">{f.value}</span>
                      <div className="text-[10px] text-slate-500">{f.status}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Machine Learning Feature Contribution Card */}
          <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div className="flex items-center space-x-2">
                <BrainCircuit className="h-4 w-4 text-indigo-400" />
                <h3 className="text-sm font-bold text-slate-100">ML Model Feature Importance</h3>
              </div>
              <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-800">
                Trained AI
              </span>
            </div>

            {explanation.ml_feature_explanation?.contributions ? (
              <div className="space-y-3">
                <div className="text-xs text-slate-400">
                  Model: <span className="text-indigo-300 font-semibold">{explanation.ml_feature_explanation.model_type}</span>
                </div>
                <div className="space-y-2">
                  {explanation.ml_feature_explanation.contributions.map((c: any, i: number) => (
                    <div key={i} className="p-3 rounded-xl bg-slate-950/60 border border-slate-800/80 space-y-1.5">
                      <div className="flex items-center justify-between text-xs">
                        <span className="font-semibold text-slate-200">{c.feature}</span>
                        <span className="font-mono text-indigo-400 font-bold">
                          Weight: {(c.importance_weight * 100).toFixed(1)}%
                        </span>
                      </div>
                      <div className="w-full h-1.5 bg-slate-900 rounded-full overflow-hidden">
                        <div
                          className="h-full bg-gradient-to-r from-indigo-500 to-cyan-400 rounded-full"
                          style={{ width: `${Math.min(100, c.importance_weight * 100)}%` }}
                        />
                      </div>
                      <div className="flex items-center justify-between text-[10px] text-slate-500">
                        <span>Grid Value: {c.value}</span>
                        <span>{c.direction}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ) : (
              <div className="p-8 text-center bg-slate-950/40 rounded-xl border border-dashed border-slate-800 text-xs text-slate-500 space-y-2">
                <BrainCircuit className="h-8 w-8 mx-auto text-slate-600 opacity-60" />
                <p>No trained ML model active on current session.</p>
                <p className="text-[11px] text-slate-400">
                  Upload a labelled training set in the Machine Learning tab to enable AI feature contributions.
                </p>
              </div>
            )}
          </div>
        </div>
      ) : null}
    </div>
  );
};
