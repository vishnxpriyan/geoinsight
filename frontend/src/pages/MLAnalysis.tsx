import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { MetricCard } from '../components/MetricCard';
import { FileUploader } from '../components/FileUploader';
import { LoadingState } from '../components/LoadingState';
import { ErrorState } from '../components/ErrorState';
import {
  BrainCircuit, Database, CheckCircle2, ArrowRight,
  Sliders, Play, RefreshCw, BarChart3, AlertOctagon
} from 'lucide-react';

export const MLAnalysis: React.FC = () => {
  const { datasets, mlResult, setMlResult, setCurrentPage } = useApp();

  const [selectedDatasetId, setSelectedDatasetId] = useState<string>(
    datasets.find((d) => d.type === 'ml_training')?.id || ''
  );
  const [modelType, setModelType] = useState('Random Forest');
  const [featureCols, setFeatureCols] = useState<string[]>([]);
  const [targetCol, setTargetCol] = useState<string>('');
  const [testSize, setTestSize] = useState(0.25);

  const [datasetColumns, setDatasetColumns] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleDatasetChange = async (dsId: string) => {
    setSelectedDatasetId(dsId);
    if (!dsId) {
      setDatasetColumns([]);
      setFeatureCols([]);
      setTargetCol('');
      return;
    }

    try {
      const res = await api.getDatasetColumns(dsId);
      setDatasetColumns(res.columns);
      const numerics = res.columns.filter((c: any) => c.is_numeric).map((c: any) => c.column);
      setFeatureCols(numerics.slice(0, 4));
      const nonNumeric = res.columns.find((c: any) => !c.is_numeric);
      if (nonNumeric) setTargetCol(nonNumeric.column);
      else if (res.columns.length > 0) setTargetCol(res.columns[res.columns.length - 1].column);
    } catch (e) {
      console.error(e);
    }
  };

  const handleTrain = async () => {
    if (!selectedDatasetId) {
      setError('Please select an uploaded labelled dataset.');
      return;
    }
    if (featureCols.length === 0) {
      setError('Please select at least one numeric feature column.');
      return;
    }
    if (!targetCol) {
      setError('Please select a target classification column.');
      return;
    }

    try {
      setLoading(true);
      setError(null);

      const res = await api.trainMLModel({
        dataset_id: selectedDatasetId,
        feature_columns: featureCols,
        target_column: targetCol,
        model_type: modelType,
        test_size: testSize,
      });

      setMlResult(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Model training failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-indigo-400 uppercase tracking-wider">
            <BrainCircuit className="h-3.5 w-3.5" />
            <span>Step 11 of 11</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
            Machine Learning Pipeline &amp; Model Evaluation
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Train Scikit-Learn decision models on validated real datasets. Strictly refuses synthetic or hardcoded metrics.
          </p>
        </div>
      </div>

      {/* Training Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Config Panel */}
        <div className="space-y-4">
          <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
            <div className="flex items-center space-x-2 text-xs font-bold text-slate-200 border-b border-slate-800 pb-3">
              <Sliders className="h-4 w-4 text-indigo-400" />
              <span>Training Hyperparameters</span>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300">Training Dataset</label>
              <select
                value={selectedDatasetId}
                onChange={(e) => handleDatasetChange(e.target.value)}
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
              >
                <option value="">-- Choose Dataset --</option>
                {datasets.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name} ({d.records} rows)
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300">Model Algorithm</label>
              <select
                value={modelType}
                onChange={(e) => setModelType(e.target.value)}
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
              >
                <option value="Random Forest">Random Forest Classifier</option>
                <option value="Decision Tree">Decision Tree Classifier</option>
                <option value="Logistic Regression">Logistic Regression</option>
              </select>
            </div>

            {datasetColumns.length > 0 && (
              <>
                <div>
                  <label className="text-xs font-semibold text-slate-300">Target Column (Label)</label>
                  <select
                    value={targetCol}
                    onChange={(e) => setTargetCol(e.target.value)}
                    className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-indigo-300 font-mono focus:outline-none focus:border-indigo-500"
                  >
                    {datasetColumns.map((c) => (
                      <option key={c.column} value={c.column}>
                        {c.column} ({c.type})
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-300">Feature Columns (Numeric)</label>
                  <div className="mt-1.5 max-h-36 overflow-y-auto space-y-1.5 p-2 bg-slate-950 rounded-xl border border-slate-800 text-xs">
                    {datasetColumns
                      .filter((c) => c.column !== targetCol)
                      .map((c) => (
                        <label key={c.column} className="flex items-center space-x-2 text-slate-300 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={featureCols.includes(c.column)}
                            onChange={(e) => {
                              if (e.target.checked) setFeatureCols([...featureCols, c.column]);
                              else setFeatureCols(featureCols.filter((f) => f !== c.column));
                            }}
                            className="rounded border-slate-700 bg-slate-900 text-indigo-600 focus:ring-0"
                          />
                          <span className="font-mono text-[11px] truncate">{c.column}</span>
                        </label>
                      ))}
                  </div>
                </div>
              </>
            )}

            <div>
              <div className="flex justify-between text-xs text-slate-300 mb-1">
                <span>Test Split Fraction</span>
                <span className="font-mono">{(testSize * 100).toFixed(0)}%</span>
              </div>
              <input
                type="range"
                min="0.1"
                max="0.5"
                step="0.05"
                value={testSize}
                onChange={(e) => setTestSize(parseFloat(e.target.value))}
                className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-indigo-500"
              />
            </div>

            <button
              onClick={handleTrain}
              disabled={loading || !selectedDatasetId}
              className="w-full py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-indigo-600/20 flex items-center justify-center space-x-2 transition"
            >
              {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              <span>Train &amp; Evaluate Model</span>
            </button>
          </div>

          <FileUploader
            datasetType="ml_training"
            title="Upload Training Dataset"
            description="CSV or Excel file with labelled target classes."
            onUploadSuccess={(res) => handleDatasetChange(res.dataset_id)}
          />
        </div>

        {/* Right 2 Columns: Evaluation Metrics */}
        <div className="lg:col-span-2 space-y-4">
          {error && <ErrorState message={error} onRetry={handleTrain} />}

          {mlResult ? (
            <div className="space-y-4">
              <div className="grid grid-cols-4 gap-3">
                <MetricCard
                  title="Accuracy"
                  value={`${(mlResult.metrics.accuracy * 100).toFixed(1)}%`}
                  subtitle="Holdout Test Split"
                  colorScheme="emerald"
                />
                <MetricCard
                  title="Precision"
                  value={`${(mlResult.metrics.precision * 100).toFixed(1)}%`}
                  subtitle="Weighted Average"
                  colorScheme="blue"
                />
                <MetricCard
                  title="Recall"
                  value={`${(mlResult.metrics.recall * 100).toFixed(1)}%`}
                  subtitle="True Positive Rate"
                  colorScheme="blue"
                />
                <MetricCard
                  title="F1 Score"
                  value={mlResult.metrics.f1_score.toFixed(3)}
                  subtitle="Harmonic Mean"
                  colorScheme="amber"
                />
              </div>

              {/* Confusion Matrix Table */}
              <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm space-y-3">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                  Empirical Confusion Matrix
                </h4>
                <div className="overflow-x-auto">
                  <table className="text-xs text-center font-mono w-full max-w-md">
                    <thead>
                      <tr className="text-slate-400 text-[11px]">
                        <th className="p-2 text-left font-sans">Actual \ Pred</th>
                        {mlResult.metrics.classes.map((c, i) => (
                          <th key={i} className="p-2 text-indigo-300 font-semibold">{c}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60">
                      {mlResult.metrics.confusion_matrix.map((row, rIdx) => (
                        <tr key={rIdx}>
                          <td className="p-2 text-left font-sans text-slate-300 font-medium">
                            {mlResult.metrics.classes[rIdx]}
                          </td>
                          {row.map((cell, cIdx) => (
                            <td
                              key={cIdx}
                              className={`p-2 font-bold ${
                                rIdx === cIdx ? 'bg-emerald-500/20 text-emerald-300' : 'bg-slate-950 text-slate-400'
                              }`}
                            >
                              {cell}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Classification Report Raw View */}
              <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm space-y-2">
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
                  Detailed Scikit-Learn Classification Report
                </h4>
                <pre className="p-3 bg-slate-950 rounded-xl text-[11px] text-slate-300 overflow-x-auto font-mono leading-relaxed border border-slate-850">
                  {mlResult.metrics.classification_report}
                </pre>
              </div>
            </div>
          ) : (
            <div className="p-12 text-center rounded-2xl bg-slate-900/30 border border-dashed border-slate-800 text-xs text-slate-400 space-y-2">
              <BrainCircuit className="h-10 w-10 mx-auto text-slate-600 opacity-60" />
              <p className="font-bold text-slate-300">No ML Model Trained Yet</p>
              <p className="max-w-md mx-auto text-[11px] text-slate-500">
                Upload a labelled dataset and select features above to train a classifier and view authentic evaluation metrics.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
