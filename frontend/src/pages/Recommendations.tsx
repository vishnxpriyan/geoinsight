import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { MetricCard } from '../components/MetricCard';
import { MapView } from '../components/MapView';
import { DataTable } from '../components/DataTable';
import { ErrorState } from '../components/ErrorState';
import {
  Navigation, Sliders, ArrowRight, ShieldCheck,
  AlertTriangle, RefreshCw, GitCompare, Building, Sparkles
} from 'lucide-react';

export const Recommendations: React.FC = () => {
  const {
    studyArea, osmStatus, shadowSummary, recommendations, setRecommendations,
    setCurrentPage, setScenario
  } = useApp();

  const [serviceTarget, setServiceTarget] = useState('Hospital');
  const [minDistM, setMinDistM] = useState('500');
  const [shadowWeight, setShadowWeight] = useState(50);
  const [facilityWeight, setFacilityWeight] = useState(30);
  const [coverageWeight, setCoverageWeight] = useState(20);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleGenerate = async () => {
    try {
      setLoading(true);
      setError(null);

      const params = {
        service_target: serviceTarget,
        min_facility_distance_m: parseFloat(minDistM) || 500,
        max_candidates: 10,
        weights: {
          shadow_proximity: shadowWeight,
          existing_facility_distance: facilityWeight,
          parcel_area_or_coverage: coverageWeight,
        },
      };

      const res = await api.generateRecommendations(params);
      setRecommendations(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Recommendation generation failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleSimulateCandidate = async (candidate: any) => {
    try {
      setLoading(true);
      const res = await api.simulateScenario({
        service_type: serviceTarget,
        latitude: candidate.latitude,
        longitude: candidate.longitude,
        scenario_label: `Hypothetical ${serviceTarget} at ${candidate.candidate_id}`,
      });
      setScenario(res);
      setCurrentPage('scenario');
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Scenario simulation failed.');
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
            <Navigation className="h-3.5 w-3.5" />
            <span>Step 9 of 10</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
            Potentially Suitable Candidate Site Recommendations
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Identifies and ranks candidate locations to resolve service shadows while maintaining safe separation from existing facilities.
          </p>
        </div>

        {recommendations && (
          <button
            onClick={() => setCurrentPage('scenario')}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white text-xs font-bold flex items-center space-x-2 shadow-md transition"
          >
            <span>Proceed to What-If Simulation</span>
            <ArrowRight className="h-4 w-4" />
          </button>
        )}
      </div>

      {/* Mandatory Statutory Disclaimer Banner */}
      <div className="p-4 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs flex items-start space-x-3">
        <AlertTriangle className="h-5 w-5 shrink-0 text-amber-400 mt-0.5" />
        <div className="space-y-0.5">
          <span className="font-bold text-amber-200 uppercase tracking-wide text-[11px]">
            Land Availability &amp; Decision Support Notice
          </span>
          <p className="text-[11px] text-amber-300/90 leading-relaxed">
            Candidate sites represent spatial suitability based on geometric distance and deficit models.
            They do <b>NOT</b> establish legal land ownership, statutory zoning approval, environmental clearance, or construction permission.
          </p>
        </div>
      </div>

      {/* Configuration & KPIs */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Parameter Panel */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
          <div className="flex items-center space-x-2 text-xs font-bold text-slate-200 border-b border-slate-800 pb-3">
            <Sliders className="h-4 w-4 text-cyan-400" />
            <span>Suitability Multi-Criteria Weights</span>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-300">Target Public Service</label>
            <select
              value={serviceTarget}
              onChange={(e) => setServiceTarget(e.target.value)}
              className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
            >
              <option value="Hospital">Hospital / Healthcare Facility</option>
              <option value="School">School / Educational Campus</option>
              <option value="Bus Stop">Public Bus / Transit Terminal</option>
            </select>
          </div>

          <div>
            <label className="text-xs font-semibold text-slate-300">Min Separation from Existing (m)</label>
            <input
              type="number"
              step="100"
              min="100"
              value={minDistM}
              onChange={(e) => setMinDistM(e.target.value)}
              className="w-full mt-1 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-blue-500 font-mono"
            />
          </div>

          <div className="space-y-3 text-xs pt-1">
            <div>
              <div className="flex justify-between text-slate-300 font-semibold mb-1">
                <span>Shadow Deficit Proximity</span>
                <span className="font-mono">{shadowWeight}%</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={shadowWeight}
                onChange={(e) => setShadowWeight(parseInt(e.target.value))}
                className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
            </div>

            <div>
              <div className="flex justify-between text-slate-300 font-semibold mb-1">
                <span>Facility Separation Gap</span>
                <span className="font-mono">{facilityWeight}%</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={facilityWeight}
                onChange={(e) => setFacilityWeight(parseInt(e.target.value))}
                className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
            </div>

            <div>
              <div className="flex justify-between text-slate-300 font-semibold mb-1">
                <span>Deficit Coverage Area</span>
                <span className="font-mono">{coverageWeight}%</span>
              </div>
              <input
                type="range"
                min="0"
                max="100"
                value={coverageWeight}
                onChange={(e) => setCoverageWeight(parseInt(e.target.value))}
                className="w-full h-1.5 bg-slate-950 rounded-lg appearance-none cursor-pointer accent-blue-500"
              />
            </div>
          </div>

          <button
            onClick={handleGenerate}
            disabled={loading}
            className="w-full py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-cyan-600/20 flex items-center justify-center space-x-2 transition"
          >
            {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Navigation className="h-4 w-4" />}
            <span>Generate &amp; Rank Candidate Sites</span>
          </button>
        </div>

        {/* Right 2 Columns: Map & KPI */}
        <div className="lg:col-span-2 space-y-4">
          <div className="grid grid-cols-3 gap-3">
            <MetricCard
              title="Candidates"
              value={recommendations?.candidate_count ?? null}
              subtitle="Ranked Locations"
              icon={Navigation}
              colorScheme="blue"
            />
            <MetricCard
              title="Top Score"
              value={recommendations?.top_candidates[0] ? `${recommendations.top_candidates[0].suitability_score.toFixed(1)}/100` : null}
              subtitle="Rank 1 Candidate"
              colorScheme="emerald"
            />
            <MetricCard
              title="Target Facility"
              value={serviceTarget}
              subtitle="Intervention Type"
              colorScheme="amber"
            />
          </div>

          {error && <ErrorState message={error} onRetry={handleGenerate} />}

          <MapView
            center={studyArea?.center}
            boundaryGeoJson={studyArea?.boundary_geojson}
            gridGeoJson={shadowSummary?.grid_geojson}
            hospitalsGeoJson={osmStatus?.layers?.['Hospital']}
            schoolsGeoJson={osmStatus?.layers?.['School']}
            busStopsGeoJson={osmStatus?.layers?.['Bus Stop']}
            candidateSites={recommendations?.top_candidates || []}
            height="400px"
          />
        </div>
      </div>

      {/* Ranked Candidate Sites Table */}
      {recommendations && recommendations.top_candidates.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-sm font-bold text-slate-200">
            Ranked Candidate Sites (Click &lsquo;Simulate&rsquo; to run What-If Analysis)
          </h3>

          <DataTable
            data={recommendations.top_candidates}
            columns={[
              {
                header: 'Rank',
                accessor: (r: any) => (
                  <span className="font-bold text-cyan-400">
                    Rank {recommendations.top_candidates.indexOf(r) + 1}
                  </span>
                ),
              },
              { header: 'Candidate ID', accessor: 'candidate_id', sortKey: 'candidate_id' },
              {
                header: 'Suitability Score',
                accessor: (r) => (
                  <span className="font-bold text-emerald-400 font-mono">
                    {r.suitability_score.toFixed(1)} / 100
                  </span>
                ),
                sortKey: 'suitability_score',
              },
              {
                header: 'Coordinates (Lat, Lon)',
                accessor: (r) => `${r.latitude.toFixed(4)}, ${r.longitude.toFixed(4)}`,
              },
              {
                header: 'Shadows Served',
                accessor: (r) => `${r.shadow_grids_served} cells`,
                sortKey: 'shadow_grids_served',
              },
              {
                header: 'Deficit Proximity',
                accessor: (r) => `${r.distance_to_shadow_m.toFixed(0)} m`,
              },
              {
                header: 'Action',
                accessor: (r) => (
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleSimulateCandidate(r);
                    }}
                    className="px-2.5 py-1 rounded bg-blue-600/80 hover:bg-blue-500 text-white text-[11px] font-semibold flex items-center space-x-1 transition shadow-sm"
                  >
                    <GitCompare className="h-3 w-3" />
                    <span>Simulate What-If</span>
                  </button>
                ),
              },
            ]}
            pageSize={5}
          />
        </div>
      )}
    </div>
  );
};
