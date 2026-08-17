import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { MetricCard } from '../components/MetricCard';
import { MapView } from '../components/MapView';
import { ErrorState } from '../components/ErrorState';
import {
  GitCompare, Play, ArrowRight, CheckCircle2,
  AlertTriangle, RefreshCw, Layers, TrendingUp
} from 'lucide-react';

export const ScenarioAnalysis: React.FC = () => {
  const {
    studyArea, osmStatus, accessibility, shadowSummary,
    recommendations, scenario, setScenario
  } = useApp();

  const [serviceType, setServiceType] = useState('Hospital');
  const [lat, setLat] = useState<string>(
    recommendations?.top_candidates?.[0]?.latitude?.toString() || '10.7905'
  );
  const [lon, setLon] = useState<string>(
    recommendations?.top_candidates?.[0]?.longitude?.toString() || '78.7047'
  );
  const [label, setLabel] = useState('Simulation #1');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleRunSimulation = async () => {
    const latitude = parseFloat(lat);
    const longitude = parseFloat(lon);
    if (isNaN(latitude) || isNaN(longitude)) {
      setError('Please enter valid numeric latitude and longitude.');
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const res = await api.simulateScenario({
        service_type: serviceType,
        latitude,
        longitude,
        scenario_label: label,
      });
      setScenario(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Simulation failed.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-400 uppercase tracking-wider">
          <GitCompare className="h-3.5 w-3.5" />
          <span>Step 10 of 10</span>
        </div>
        <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
          What-If Scenario Simulation Engine
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Simulate the hypothetical construction of a public facility at any coordinate and quantify empirical improvements in accessibility and shadow zone reduction.
        </p>
      </div>

      {/* Notice Banner */}
      <div className="p-4 rounded-xl bg-blue-500/10 border border-blue-500/30 text-blue-300 text-xs flex items-center space-x-2">
        <AlertTriangle className="h-4 w-4 text-cyan-400 shrink-0" />
        <span>
          <b>Scenario Simulation Only:</b> Results represent mathematical recalculations of network accessibility and do not represent real-world construction.
        </span>
      </div>

      {/* Control Form & Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Config Form */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
          <div className="flex items-center space-x-2 text-xs font-bold text-slate-200 border-b border-slate-800 pb-3">
            <Play className="h-4 w-4 text-cyan-400" />
            <span>Simulate Hypothetical Facility</span>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-300">Hypothetical Service Type</label>
            <select
              value={serviceType}
              onChange={(e) => setServiceType(e.target.value)}
              className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
            >
              <option value="Hospital">New Hospital / Trauma Center</option>
              <option value="School">New High School / Educational Campus</option>
              <option value="Bus Stop">New Transit Hub / Bus Station</option>
            </select>
          </div>

          {/* Candidate Quick Selector */}
          {recommendations?.top_candidates && recommendations.top_candidates.length > 0 && (
            <div>
              <label className="text-[11px] font-semibold text-slate-400">Quick-Fill from Candidate Sites</label>
              <select
                onChange={(e) => {
                  const cand = recommendations.top_candidates.find((c) => c.candidate_id === e.target.value);
                  if (cand) {
                    setLat(cand.latitude.toString());
                    setLon(cand.longitude.toString());
                    setLabel(`Simulation at ${cand.candidate_id}`);
                  }
                }}
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-cyan-300 font-mono focus:outline-none"
              >
                <option value="">-- Choose Ranked Candidate Site --</option>
                {recommendations.top_candidates.map((c) => (
                  <option key={c.candidate_id} value={c.candidate_id}>
                    {c.candidate_id} (Score: {c.suitability_score.toFixed(1)})
                  </option>
                ))}
              </select>
            </div>
          )}

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="text-xs font-semibold text-slate-300">Latitude</label>
              <input
                type="text"
                value={lat}
                onChange={(e) => setLat(e.target.value)}
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-200 focus:outline-none font-mono"
              />
            </div>
            <div>
              <label className="text-xs font-semibold text-slate-300">Longitude</label>
              <input
                type="text"
                value={lon}
                onChange={(e) => setLon(e.target.value)}
                className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-200 focus:outline-none font-mono"
              />
            </div>
          </div>

          <button
            onClick={handleRunSimulation}
            disabled={loading}
            className="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-blue-600/20 flex items-center justify-center space-x-2 transition"
          >
            {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
            <span>Run What-If Simulation</span>
          </button>
        </div>

        {/* Right 2 Columns: Before vs After Metrics */}
        <div className="lg:col-span-2 space-y-4">
          {error && <ErrorState message={error} onRetry={handleRunSimulation} />}

          {scenario ? (
            <div className="space-y-4">
              <div className="grid grid-cols-4 gap-3">
                <MetricCard
                  title="Shadow Reduction"
                  value={`-${scenario.shadow_reduction_count}`}
                  subtitle={`${scenario.shadow_reduction_percentage}% fewer deficit cells`}
                  colorScheme="emerald"
                />
                <MetricCard
                  title="Remaining Shadows"
                  value={scenario.remaining_shadow_count}
                  subtitle={`Down from ${scenario.baseline_shadow_count}`}
                  colorScheme="rose"
                />
                <MetricCard
                  title="Accessibility Gain"
                  value={`+${scenario.accessibility_gain_percentage}%`}
                  subtitle={`Mean: ${scenario.baseline_accessibility_mean} → ${scenario.simulated_accessibility_mean}`}
                  colorScheme="blue"
                />
                <MetricCard
                  title="Residents Impacted"
                  value={scenario.population_positively_impacted ? scenario.population_positively_impacted.toLocaleString() : '--'}
                  subtitle="Shifted out of Shadow"
                  colorScheme="amber"
                />
              </div>

              {/* Before vs After Map Comparison */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-1.5">
                  <span className="text-xs font-bold text-slate-400 uppercase tracking-wider">
                    Before Facility (Baseline)
                  </span>
                  <MapView
                    center={studyArea?.center}
                    boundaryGeoJson={studyArea?.boundary_geojson}
                    gridGeoJson={scenario.baseline_geojson}
                    height="320px"
                    showLegend={false}
                  />
                </div>

                <div className="space-y-1.5">
                  <span className="text-xs font-bold text-emerald-400 uppercase tracking-wider">
                    After Simulated Facility (Hypothetical)
                  </span>
                  <MapView
                    center={studyArea?.center}
                    boundaryGeoJson={studyArea?.boundary_geojson}
                    gridGeoJson={scenario.simulated_geojson}
                    candidateSites={[{
                      latitude: scenario.facility_coordinate[0],
                      longitude: scenario.facility_coordinate[1],
                      candidate_id: 'SIMULATED FACILITY',
                      suitability_score: 100,
                      shadow_grids_served: scenario.shadow_reduction_count,
                      distance_to_shadow_m: 0,
                    }]}
                    height="320px"
                    showLegend={false}
                  />
                </div>
              </div>
            </div>
          ) : (
            <div className="p-12 text-center rounded-2xl bg-slate-900/30 border border-dashed border-slate-800 text-xs text-slate-400 space-y-2">
              <GitCompare className="h-10 w-10 mx-auto text-slate-600 opacity-60" />
              <p className="font-bold text-slate-300">No Simulation Executed</p>
              <p className="max-w-md mx-auto text-[11px] text-slate-500">
                Choose candidate coordinates on the left and click &lsquo;Run What-If Simulation&rsquo; to evaluate impact.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
