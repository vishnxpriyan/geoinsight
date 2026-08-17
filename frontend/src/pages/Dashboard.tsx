import React from 'react';
import { useApp } from '../context/AppContext';
import { MetricCard } from '../components/MetricCard';
import { StatusBadge } from '../components/StatusBadge';
import { MapView } from '../components/MapView';
import {
  MapPin, AlertTriangle, Users, Navigation, Gauge,
  Activity, ArrowRight, Building, GraduationCap, Bus, CheckCircle2
} from 'lucide-react';

export const Dashboard: React.FC = () => {
  const {
    setCurrentPage, studyArea, osmStatus, gridSummary,
    accessibility, shadowSummary, population, recommendations,
    setSelectedGridId
  } = useApp();

  const totalFacilities = osmStatus?.counts
    ? Object.entries(osmStatus.counts).reduce(
        (acc, [k, v]) => (['Hospital', 'School', 'Bus Stop'].includes(k) ? acc + v : acc),
        0
      )
    : null;

  return (
    <div className="space-y-6">
      {/* Top Header Banner */}
      <div className="p-6 rounded-2xl bg-gradient-to-r from-slate-900 via-blue-950/40 to-slate-900 border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center space-x-2">
            <span className="text-xs font-semibold uppercase tracking-wider text-cyan-400">
              Executive Dashboard
            </span>
            <span className="text-slate-600">&bull;</span>
            <StatusBadge status={studyArea ? 'Ready' : 'Not provided'} />
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white">
            {studyArea ? studyArea.label : 'Select Study Area to Begin Analysis'}
          </h2>
          <p className="text-xs text-slate-400">
            {studyArea
              ? `Area: ${studyArea.area_km2.toFixed(1)} km² | Live OSM Data Connected`
              : 'Choose a city or administrative boundary to load live OpenStreetMap features and generate accessibility models.'}
          </p>
        </div>

        <div className="flex items-center space-x-3">
          {!studyArea ? (
            <button
              onClick={() => setCurrentPage('location')}
              className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold flex items-center space-x-2 transition shadow-md shadow-blue-600/20"
            >
              <MapPin className="h-4 w-4" />
              <span>Select Location</span>
            </button>
          ) : (
            <button
              onClick={() => setCurrentPage('accessibility')}
              className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold flex items-center space-x-2 transition shadow-md shadow-cyan-600/20"
            >
              <Gauge className="h-4 w-4" />
              <span>Run Accessibility</span>
            </button>
          )}
        </div>
      </div>

      {/* KPI Cards Row */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        <MetricCard
          title="Study Area"
          value={studyArea ? `${studyArea.area_km2.toFixed(1)} km²` : null}
          subtitle={studyArea ? 'Resolved Polygon' : 'Awaiting Selection'}
          icon={MapPin}
          colorScheme="blue"
        />
        <MetricCard
          title="OSM Facilities"
          value={totalFacilities !== null ? totalFacilities : null}
          subtitle={
            osmStatus
              ? `🏥 ${osmStatus.counts['Hospital'] || 0} | 🏫 ${osmStatus.counts['School'] || 0} | 🚌 ${osmStatus.counts['Bus Stop'] || 0}`
              : 'Live OSM POIs'
          }
          icon={Building}
          colorScheme="emerald"
        />
        <MetricCard
          title="Grid Cells"
          value={gridSummary?.total_cells ?? null}
          subtitle={gridSummary ? `${gridSummary.grid_size_m}m Metric Grid` : 'Uninitialized'}
          icon={Activity}
          colorScheme="slate"
        />
        <MetricCard
          title="Service Shadows"
          value={shadowSummary?.shadow_count ?? null}
          subtitle={
            shadowSummary
              ? `${((shadowSummary.shadow_count / shadowSummary.total_grids) * 100).toFixed(1)}% of cells underserved`
              : 'Awaiting Analysis'
          }
          icon={AlertTriangle}
          colorScheme="rose"
        />
        <MetricCard
          title="Candidate Sites"
          value={recommendations?.candidate_count ?? null}
          subtitle={recommendations ? `Top Suitability: ${recommendations.top_candidates[0]?.suitability_score?.toFixed(1) || 0}/100` : 'Awaiting Recommendation'}
          icon={Navigation}
          colorScheme="amber"
        />
      </div>

      {/* Main Map & Summary Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Large Interactive Map */}
        <div className="lg:col-span-2 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-slate-200 flex items-center space-x-2">
              <MapPin className="h-4 w-4 text-cyan-400" />
              <span>Spatial Accessibility &amp; Shadow Map</span>
            </h3>
            <button
              onClick={() => setCurrentPage('interactive_map')}
              className="text-xs text-blue-400 hover:text-blue-300 flex items-center space-x-1"
            >
              <span>Full Map Workspace</span>
              <ArrowRight className="h-3 w-3" />
            </button>
          </div>

          <MapView
            center={studyArea?.center}
            boundaryGeoJson={studyArea?.boundary_geojson}
            gridGeoJson={shadowSummary?.grid_geojson || accessibility?.grid_geojson || gridSummary?.grid_geojson}
            hospitalsGeoJson={osmStatus?.layers?.['Hospital']}
            schoolsGeoJson={osmStatus?.layers?.['School']}
            busStopsGeoJson={osmStatus?.layers?.['Bus Stop']}
            candidateSites={recommendations?.top_candidates || []}
            onGridClick={(id) => {
              setSelectedGridId(id);
              setCurrentPage('explainability');
            }}
            height="460px"
          />
        </div>

        {/* Right Summaries Panel */}
        <div className="space-y-4">
          {/* Analysis Status Inventory */}
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-3">
            <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">
              Layer Readiness Status
            </h4>
            <div className="space-y-2 text-xs">
              <div className="flex items-center justify-between p-2 rounded bg-slate-950/60">
                <span className="text-slate-300">OpenStreetMap POIs</span>
                <StatusBadge status={osmStatus?.is_loaded ? 'Loaded' : 'Not provided'} />
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-slate-950/60">
                <span className="text-slate-300">Road Network (OSM)</span>
                <StatusBadge status={osmStatus?.road_network_loaded ? 'Loaded' : 'Not provided'} />
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-slate-950/60">
                <span className="text-slate-300">Accessibility Index</span>
                <StatusBadge status={accessibility ? 'Loaded' : 'Not provided'} />
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-slate-950/60">
                <span className="text-slate-300">Service Shadows</span>
                <StatusBadge status={shadowSummary ? 'Loaded' : 'Not provided'} />
              </div>
              <div className="flex items-center justify-between p-2 rounded bg-slate-950/60">
                <span className="text-slate-300">Candidate Sites</span>
                <StatusBadge status={recommendations ? 'Loaded' : 'Not provided'} />
              </div>
            </div>
          </div>

          {/* Top Candidates Quick Table */}
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800 space-y-3">
            <div className="flex items-center justify-between">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-400">
                Top Candidate Sites
              </h4>
              <button
                onClick={() => setCurrentPage('recommendations')}
                className="text-[11px] text-cyan-400 hover:underline"
              >
                View All
              </button>
            </div>

            {recommendations?.top_candidates && recommendations.top_candidates.length > 0 ? (
              <div className="space-y-2">
                {recommendations.top_candidates.slice(0, 3).map((c, i) => (
                  <div key={i} className="p-2.5 rounded-lg bg-slate-950/80 border border-slate-800/80 text-xs space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-cyan-400">{c.candidate_id}</span>
                      <span className="font-mono text-xs text-slate-300 bg-slate-800 px-1.5 py-0.5 rounded">
                        Score: {c.suitability_score.toFixed(1)}
                      </span>
                    </div>
                    <div className="text-[11px] text-slate-400">
                      Serves {c.shadow_grids_served} shadow cells | Distance: {c.distance_to_shadow_m.toFixed(0)}m
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-slate-500 italic">
                No candidate sites generated yet. Run recommendation analysis.
              </p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
