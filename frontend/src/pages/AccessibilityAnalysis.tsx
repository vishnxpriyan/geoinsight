import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { MetricCard } from '../components/MetricCard';
import { MapView } from '../components/MapView';
import { DataTable } from '../components/DataTable';
import { LoadingState } from '../components/LoadingState';
import { ErrorState } from '../components/ErrorState';
import {
  Gauge, Sliders, ArrowRight, Activity, Route, RefreshCw, Info
} from 'lucide-react';
import {
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid
} from 'recharts';

export const AccessibilityAnalysis: React.FC = () => {
  const {
    studyArea, osmStatus, gridSummary, accessibility, setAccessibility, setCurrentPage
  } = useApp();

  const [hospitalWeight, setHospitalWeight] = useState(50);
  const [schoolWeight, setSchoolWeight] = useState(30);
  const [busWeight, setBusWeight] = useState(20);
  const [useNetwork, setUseNetwork] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const totalWeight = hospitalWeight + schoolWeight + busWeight;

  const handleRunAnalysis = async () => {
    try {
      setLoading(true);
      setError(null);

      const weights = {
        hospital: hospitalWeight,
        school: schoolWeight,
        bus_stop: busWeight,
      };

      const res = await api.analyzeAccessibility(weights, useNetwork);
      setAccessibility(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Accessibility calculation failed.');
    } finally {
      setLoading(false);
    }
  };

  // Build chart distribution data from GeoJSON features if available
  const scoreBuckets = [
    { range: '0-20 (Severe Deficit)', count: 0 },
    { range: '20-40 (Poor)', count: 0 },
    { range: '40-60 (Moderate)', count: 0 },
    { range: '60-80 (Good)', count: 0 },
    { range: '80-100 (Optimal)', count: 0 },
  ];

  const gridFeatures = accessibility?.grid_geojson?.features || [];
  gridFeatures.forEach((f: any) => {
    const s = f.properties?.accessibility_score;
    if (s !== undefined && s !== null) {
      if (s < 20) scoreBuckets[0].count++;
      else if (s < 40) scoreBuckets[1].count++;
      else if (s < 60) scoreBuckets[2].count++;
      else if (s < 80) scoreBuckets[3].count++;
      else scoreBuckets[4].count++;
    }
  });

  const tableData = gridFeatures.map((f: any) => ({
    grid_id: f.properties?.grid_id,
    accessibility_score: f.properties?.accessibility_score,
    hospital_dist_km: f.properties?.hospital_distance_m ? (f.properties.hospital_distance_m / 1000).toFixed(2) : '--',
    school_dist_km: f.properties?.school_distance_m ? (f.properties.school_distance_m / 1000).toFixed(2) : '--',
    bus_dist_km: f.properties?.bus_stop_distance_m ? (f.properties.bus_stop_distance_m / 1000).toFixed(2) : '--',
    population: f.properties?.population ?? '--',
  }));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-400 uppercase tracking-wider">
            <Gauge className="h-3.5 w-3.5" />
            <span>Step 5 of 10</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
            Accessibility Multi-Criteria Index
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Computes shortest road network distances from grid centroids to nearest facilities, then normalizes into a 0-100 score.
          </p>
        </div>

        {accessibility && (
          <button
            onClick={() => setCurrentPage('shadows')}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-rose-600 to-amber-600 hover:from-rose-500 hover:to-amber-500 text-white text-xs font-bold flex items-center space-x-2 shadow-md transition"
          >
            <span>Proceed to Service Shadow Analysis</span>
            <ArrowRight className="h-4 w-4" />
          </button>
        )}
      </div>

      {/* Controls & Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Parameter Panel */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div className="flex items-center space-x-2 text-xs font-bold text-slate-200">
              <Sliders className="h-4 w-4 text-cyan-400" />
              <span>Service Weights Configuration</span>
            </div>
            <span className={`text-xs font-mono font-bold ${totalWeight === 100 ? 'text-emerald-400' : 'text-amber-400'}`}>
              Total: {totalWeight}%
            </span>
          </div>

          {/* Sliders */}
          <div className="space-y-3 text-xs">
            <div>
              <div className="flex justify-between text-slate-300 font-semibold mb-1">
                <span>🏥 Hospitals Weight</span>
                <span className="font-mono">{hospitalWeight}%</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={hospitalWeight}
                onChange={(e) => setHospitalWeight(parseInt(e.target.value))}
                className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
            </div>

            <div>
              <div className="flex justify-between text-slate-300 font-semibold mb-1">
                <span>🏫 Schools Weight</span>
                <span className="font-mono">{schoolWeight}%</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={schoolWeight}
                onChange={(e) => setSchoolWeight(parseInt(e.target.value))}
                className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
            </div>

            <div>
              <div className="flex justify-between text-slate-300 font-semibold mb-1">
                <span>🚌 Public Transit Weight</span>
                <span className="font-mono">{busWeight}%</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={busWeight}
                onChange={(e) => setBusWeight(parseInt(e.target.value))}
                className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
            </div>
          </div>

          {/* Network Routing Toggle */}
          <div className="pt-2 border-t border-slate-800">
            <label className="flex items-center justify-between cursor-pointer text-xs">
              <span className="text-slate-300 font-medium flex items-center space-x-1.5">
                <Route className="h-3.5 w-3.5 text-cyan-400" />
                <span>Road Network Dijkstra Routing</span>
              </span>
              <input
                type="checkbox"
                checked={useNetwork}
                onChange={(e) => setUseNetwork(e.target.checked)}
                className="h-4 w-4 rounded border-slate-700 bg-slate-950 text-blue-600 focus:ring-0 cursor-pointer"
              />
            </label>
          </div>

          {/* Mathematical Formula Note */}
          <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800/80 text-[11px] text-slate-400 space-y-1">
            <div className="font-semibold text-slate-300 flex items-center space-x-1">
              <Info className="h-3.5 w-3.5 text-cyan-400" />
              <span>Standard Normalized Formula:</span>
            </div>
            <p className="font-mono text-[10px] text-cyan-300">
              Score = &Sigma; [ W<sub>i</sub> &times; ( 1 - Dist<sub>i</sub> / MaxDist<sub>i</sub> ) ] &times; 100
            </p>
          </div>

          <button
            onClick={handleRunAnalysis}
            disabled={loading}
            className="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-blue-600/20 flex items-center justify-center space-x-2 transition"
          >
            {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Gauge className="h-4 w-4" />}
            <span>Compute Accessibility Index</span>
          </button>
        </div>

        {/* Right 2 Columns: Score KPIs and Histogram */}
        <div className="lg:col-span-2 space-y-4">
          <div className="grid grid-cols-3 gap-3">
            <MetricCard
              title="Mean Score"
              value={accessibility?.mean_score !== undefined ? `${accessibility.mean_score}/100` : null}
              subtitle="Study Area Average"
              icon={Activity}
              colorScheme="blue"
            />
            <MetricCard
              title="Min Accessibility"
              value={accessibility?.min_score !== undefined ? `${accessibility.min_score}/100` : null}
              subtitle="Worst Served Cell"
              colorScheme="rose"
            />
            <MetricCard
              title="Max Accessibility"
              value={accessibility?.max_score !== undefined ? `${accessibility.max_score}/100` : null}
              subtitle="Best Connected Cell"
              colorScheme="emerald"
            />
          </div>

          {/* Histogram Chart */}
          <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm space-y-2">
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-300">
              Accessibility Score Distribution (Cell Frequencies)
            </h4>
            <div className="h-44 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={scoreBuckets}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="range" stroke="#64748b" fontSize={10} />
                  <YAxis stroke="#64748b" fontSize={10} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '11px' }}
                  />
                  <Bar dataKey="count" fill="#38BDF8" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>

      {error && <ErrorState message={error} onRetry={handleRunAnalysis} />}

      {/* Map & Table Tabs */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-slate-200">
          Spatial Distribution Map &amp; Raw Cell Attributes
        </h3>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <MapView
            center={studyArea?.center}
            boundaryGeoJson={studyArea?.boundary_geojson}
            gridGeoJson={accessibility?.grid_geojson || gridSummary?.grid_geojson}
            hospitalsGeoJson={osmStatus?.layers?.['Hospital']}
            schoolsGeoJson={osmStatus?.layers?.['School']}
            busStopsGeoJson={osmStatus?.layers?.['Bus Stop']}
            height="420px"
          />

          <DataTable
            data={tableData}
            columns={[
              { header: 'Grid ID', accessor: 'grid_id', sortKey: 'grid_id' },
              {
                header: 'Accessibility',
                accessor: (r) => (
                  <span className="font-bold text-cyan-400">{r.accessibility_score ?? '--'}</span>
                ),
                sortKey: 'accessibility_score',
              },
              { header: 'Hospital (km)', accessor: 'hospital_dist_km', sortKey: 'hospital_dist_km' },
              { header: 'School (km)', accessor: 'school_dist_km', sortKey: 'school_dist_km' },
              { header: 'Transit (km)', accessor: 'bus_dist_km', sortKey: 'bus_dist_km' },
              { header: 'Population', accessor: 'population', sortKey: 'population' },
            ]}
            pageSize={8}
            searchPlaceholder="Filter grid cells by ID..."
          />
        </div>
      </div>
    </div>
  );
};
