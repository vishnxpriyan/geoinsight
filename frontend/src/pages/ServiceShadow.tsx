import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { MetricCard } from '../components/MetricCard';
import { StatusBadge } from '../components/StatusBadge';
import { MapView } from '../components/MapView';
import { DataTable } from '../components/DataTable';
import { LoadingState } from '../components/LoadingState';
import { ErrorState } from '../components/ErrorState';
import {
  AlertTriangle, Sliders, ArrowRight, ShieldAlert,
  Sparkles, RefreshCw, CheckCircle, Info
} from 'lucide-react';
import {
  ResponsiveContainer, PieChart, Pie, Cell, Tooltip, Legend as RechartsLegend
} from 'recharts';

export const ServiceShadow: React.FC = () => {
  const {
    studyArea, osmStatus, accessibility, shadowSummary, setShadowSummary,
    setSelectedGridId, setCurrentPage
  } = useApp();

  const [serviceFocus, setServiceFocus] = useState('All Services');
  const [hospThreshKm, setHospThreshKm] = useState('5.0');
  const [schThreshKm, setSchThreshKm] = useState('3.0');
  const [busThreshKm, setBusThreshKm] = useState('2.0');
  const [popThresh, setPopThresh] = useState('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleRunShadowDetection = async () => {
    try {
      setLoading(true);
      setError(null);

      const thresholds = {
        hospital_threshold_m: parseFloat(hospThreshKm) * 1000.0,
        school_threshold_m: parseFloat(schThreshKm) * 1000.0,
        bus_threshold_m: parseFloat(busThreshKm) * 1000.0,
        population_threshold: popThresh ? parseFloat(popThresh) : null,
      };

      const res = await api.analyzeServiceShadow(serviceFocus, thresholds);
      setShadowSummary(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Shadow detection failed.');
    } finally {
      setLoading(false);
    }
  };

  const pieData = shadowSummary
    ? [
        { name: 'Good', value: shadowSummary.good_count, color: '#10B981' },
        { name: 'Moderate', value: shadowSummary.moderate_count, color: '#F59E0B' },
        { name: 'Service Shadow', value: shadowSummary.shadow_count, color: '#EF4444' },
      ]
    : [];

  const gridFeatures = shadowSummary?.grid_geojson?.features || accessibility?.grid_geojson?.features || [];
  const tableData = gridFeatures.map((f: any) => ({
    grid_id: f.properties?.grid_id,
    classification: f.properties?.classification || 'Awaiting Run',
    accessibility_score: f.properties?.accessibility_score ?? '--',
    hospital_dist_km: f.properties?.hospital_distance_m ? (f.properties.hospital_distance_m / 1000).toFixed(2) : '--',
    school_dist_km: f.properties?.school_distance_m ? (f.properties.school_distance_m / 1000).toFixed(2) : '--',
    bus_dist_km: f.properties?.bus_stop_distance_m ? (f.properties.bus_stop_distance_m / 1000).toFixed(2) : '--',
    reason: f.properties?.classification_reason || '--',
  }));

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-rose-400 uppercase tracking-wider">
            <AlertTriangle className="h-3.5 w-3.5" />
            <span>Step 7 of 10</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
            Service Shadow Detection &amp; Spatial Deficit Analysis
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Detects underserved geographical zones (&ldquo;Service Shadows&rdquo;) exceeding maximum acceptable travel distance thresholds.
          </p>
        </div>

        {shadowSummary && (
          <button
            onClick={() => setCurrentPage('recommendations')}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-bold flex items-center space-x-2 shadow-md transition"
          >
            <span>Proceed to Candidate Recommendations</span>
            <ArrowRight className="h-4 w-4" />
          </button>
        )}
      </div>

      {/* Threshold Controls & Summary Cards */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Threshold Configuration Card */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
          <div className="flex items-center space-x-2 text-xs font-bold text-slate-200 border-b border-slate-800 pb-3">
            <Sliders className="h-4 w-4 text-cyan-400" />
            <span>Acceptable Distance Thresholds</span>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-300">Service Focus</label>
            <select
              value={serviceFocus}
              onChange={(e) => setServiceFocus(e.target.value)}
              className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
            >
              <option value="All Services">All Services Combined</option>
              <option value="Hospital">Hospital Only</option>
              <option value="School">School Only</option>
              <option value="Bus Stop">Public Transit Only</option>
            </select>
          </div>

          <div className="space-y-2 text-xs">
            <div>
              <label className="text-slate-400 font-medium">Hospital Max Acceptable Distance (km)</label>
              <input
                type="number"
                step="0.5"
                min="0.5"
                value={hospThreshKm}
                onChange={(e) => setHospThreshKm(e.target.value)}
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500 font-mono"
              />
            </div>

            <div>
              <label className="text-slate-400 font-medium">School Max Acceptable Distance (km)</label>
              <input
                type="number"
                step="0.5"
                min="0.5"
                value={schThreshKm}
                onChange={(e) => setSchThreshKm(e.target.value)}
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500 font-mono"
              />
            </div>

            <div>
              <label className="text-slate-400 font-medium">Transit Max Acceptable Distance (km)</label>
              <input
                type="number"
                step="0.5"
                min="0.5"
                value={busThreshKm}
                onChange={(e) => setBusThreshKm(e.target.value)}
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500 font-mono"
              />
            </div>
          </div>

          <button
            onClick={handleRunShadowDetection}
            disabled={loading}
            className="w-full py-2.5 rounded-xl bg-rose-600 hover:bg-rose-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-rose-600/20 flex items-center justify-center space-x-2 transition"
          >
            {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <ShieldAlert className="h-4 w-4" />}
            <span>Detect Service Shadows</span>
          </button>
        </div>

        {/* Right 2 Columns: KPI Cards & Pie Distribution */}
        <div className="lg:col-span-2 space-y-4">
          <div className="grid grid-cols-3 gap-3">
            <MetricCard
              title="Good Coverage"
              value={shadowSummary?.good_count ?? null}
              subtitle="Distance &le; 60% limit"
              colorScheme="emerald"
            />
            <MetricCard
              title="Moderate"
              value={shadowSummary?.moderate_count ?? null}
              subtitle="Distance 60-100% limit"
              colorScheme="amber"
            />
            <MetricCard
              title="Service Shadows"
              value={shadowSummary?.shadow_count ?? null}
              subtitle="Critical Deficiency Zone"
              colorScheme="rose"
            />
          </div>

          {/* Pie Chart Card */}
          {shadowSummary && (
            <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm flex flex-col sm:flex-row items-center justify-around gap-4">
              <div className="space-y-1 text-xs">
                <h4 className="font-bold text-slate-200 uppercase tracking-wider text-[11px]">
                  Classification Share
                </h4>
                <p className="text-slate-400 text-[11px] max-w-xs">
                  {((shadowSummary.shadow_count / shadowSummary.total_grids) * 100).toFixed(1)}% of grid cells in the study boundary are underserved.
                </p>
              </div>

              <div className="h-40 w-52">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={35}
                      outerRadius={65}
                      paddingAngle={4}
                      dataKey="value"
                    >
                      {pieData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '11px' }} />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}
        </div>
      </div>

      {error && <ErrorState message={error} onRetry={handleRunShadowDetection} />}

      {/* Map & Inspector */}
      <div className="space-y-3">
        <h3 className="text-sm font-bold text-slate-200">
          Service Shadow Geospatial Map (Click cell to explain deficiency)
        </h3>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <MapView
            center={studyArea?.center}
            boundaryGeoJson={studyArea?.boundary_geojson}
            gridGeoJson={shadowSummary?.grid_geojson}
            hospitalsGeoJson={osmStatus?.layers?.['Hospital']}
            schoolsGeoJson={osmStatus?.layers?.['School']}
            busStopsGeoJson={osmStatus?.layers?.['Bus Stop']}
            onGridClick={(id) => {
              setSelectedGridId(id);
              setCurrentPage('explainability');
            }}
            height="440px"
          />

          <DataTable
            data={tableData}
            columns={[
              { header: 'Grid ID', accessor: 'grid_id', sortKey: 'grid_id' },
              {
                header: 'Classification',
                accessor: (r: any) => <StatusBadge status={r.classification} />,
                sortKey: 'classification',
              },
              { header: 'Score', accessor: 'accessibility_score', sortKey: 'accessibility_score' },
              { header: 'Hosp (km)', accessor: 'hospital_dist_km', sortKey: 'hospital_dist_km' },
              { header: 'School (km)', accessor: 'school_dist_km', sortKey: 'school_dist_km' },
              {
                header: 'Reason',
                accessor: (r: any) => (
                  <span className="truncate max-w-[140px] block font-sans text-slate-400 text-[11px]" title={r.reason}>
                    {r.reason}
                  </span>
                ),
              },
            ]}
            pageSize={8}
            onRowClick={(row: any) => {
              setSelectedGridId(row.grid_id);
              setCurrentPage('explainability');
            }}
            searchPlaceholder="Filter cells by ID or classification..."
          />
        </div>
      </div>
    </div>
  );
};
