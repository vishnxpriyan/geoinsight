import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { MetricCard } from '../components/MetricCard';
import { MapView } from '../components/MapView';
import { FileUploader } from '../components/FileUploader';
import { LoadingState } from '../components/LoadingState';
import { ErrorState } from '../components/ErrorState';
import {
  Users, Database, CheckCircle2, ArrowRight, RefreshCw, BarChart2
} from 'lucide-react';

export const PopulationAnalysis: React.FC = () => {
  const {
    studyArea, datasets, population, setPopulation, setCurrentPage
  } = useApp();

  const [selectedDatasetId, setSelectedDatasetId] = useState<string>(
    datasets.find((d) => d.type === 'population')?.id || ''
  );
  const [popCol, setPopCol] = useState('population');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAttachPopulation = async () => {
    if (!selectedDatasetId) {
      setError('Please select an uploaded population dataset.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const res = await api.attachPopulation(selectedDatasetId, popCol);
      setPopulation(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Population attachment failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-400 uppercase tracking-wider">
            <Users className="h-3.5 w-3.5" />
            <span>Step 6 of 10</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
            Population Aggregation &amp; Affected Resident Analysis
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Allocates census and demographic data onto grid cells using point-in-polygon aggregation or area-weighted polygon overlays.
          </p>
        </div>
      </div>

      {/* Dataset Selection & Attachment Card */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="space-y-4">
          <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
            <div className="flex items-center space-x-2 text-xs font-bold text-slate-200 border-b border-slate-800 pb-3">
              <Database className="h-4 w-4 text-cyan-400" />
              <span>Map Demographic Dataset</span>
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300">Selected Population Dataset</label>
              {datasets.length === 0 ? (
                <p className="text-xs text-amber-400 mt-1">
                  No uploaded population datasets found. Upload one below.
                </p>
              ) : (
                <select
                  value={selectedDatasetId}
                  onChange={(e) => setSelectedDatasetId(e.target.value)}
                  className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
                >
                  <option value="">-- Choose Dataset --</option>
                  {datasets.map((d) => (
                    <option key={d.id} value={d.id}>
                      {d.name} ({d.records} records)
                    </option>
                  ))}
                </select>
              )}
            </div>

            <div>
              <label className="text-xs font-semibold text-slate-300">Population Value Column</label>
              <input
                type="text"
                value={popCol}
                onChange={(e) => setPopCol(e.target.value)}
                placeholder="e.g. population, pop_total, count"
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500 font-mono"
              />
            </div>

            <button
              onClick={handleAttachPopulation}
              disabled={loading || !selectedDatasetId}
              className="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-blue-600/20 flex items-center justify-center space-x-2 transition"
            >
              {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Users className="h-4 w-4" />}
              <span>Aggregate Population to Grid</span>
            </button>
          </div>

          <FileUploader
            datasetType="population"
            title="Upload New Population Data"
            description="CSV with coordinates or GeoJSON/Shapefile of census polygons."
            onUploadSuccess={(res) => setSelectedDatasetId(res.dataset_id)}
          />
        </div>

        {/* Right 2 Columns: KPIs & Map */}
        <div className="lg:col-span-2 space-y-4">
          <div className="grid grid-cols-3 gap-3">
            <MetricCard
              title="Total Population"
              value={population ? population.total_population.toLocaleString() : null}
              subtitle="Study Area Sum"
              icon={Users}
              colorScheme="blue"
            />
            <MetricCard
              title="Mean Density"
              value={population ? `${population.mean_density_per_km2}/km²` : null}
              subtitle="Persons per km²"
              colorScheme="emerald"
            />
            <MetricCard
              title="In Service Shadows"
              value={population?.shadow_population !== undefined && population?.shadow_population !== null ? `${population.shadow_population.toLocaleString()}` : null}
              subtitle={population?.shadow_population_percentage ? `${population.shadow_population_percentage}% of total pop` : 'Affected Residents'}
              colorScheme="rose"
            />
          </div>

          {error && <ErrorState message={error} onRetry={handleAttachPopulation} />}

          <MapView
            center={studyArea?.center}
            boundaryGeoJson={studyArea?.boundary_geojson}
            gridGeoJson={population?.grid_geojson}
            height="400px"
          />
        </div>
      </div>
    </div>
  );
};
