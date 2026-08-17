import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import { MapView } from '../components/MapView';
import { ErrorState } from '../components/ErrorState';
import { LocationSlideDrawer } from '../components/LocationSlideDrawer';
import {
  MapPin, Search, Navigation, ArrowRight, Database, RefreshCw,
  CheckCircle2, Sliders, Sparkles, Globe, Compass
} from 'lucide-react';

const PRESET_CITIES = [
  { name: 'Trichy', full: 'Trichy, Tamil Nadu, India', lat: 10.7905, lon: 78.7047 },
  { name: 'Chennai', full: 'Chennai, Tamil Nadu, India', lat: 13.0827, lon: 80.2707 },
  { name: 'Coimbatore', full: 'Coimbatore, Tamil Nadu, India', lat: 11.0168, lon: 76.9558 },
  { name: 'Madurai', full: 'Madurai, Tamil Nadu, India', lat: 9.9252, lon: 78.1198 },
  { name: 'Bengaluru', full: 'Bengaluru, Karnataka, India', lat: 12.9716, lon: 77.5946 },
];

export const LocationSelection: React.FC = () => {
  const {
    studyArea, setStudyArea, setOsmStatus, setGridSummary, setCurrentPage
  } = useApp();

  const [mode, setMode] = useState<'search' | 'slider_radius'>('slider_radius');
  const [query, setQuery] = useState('Trichy, Tamil Nadu, India');
  const [lat, setLat] = useState(10.7905);
  const [lon, setLon] = useState(78.7047);
  const [radiusKm, setRadiusKm] = useState(8);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [fetchOsmLoading, setFetchOsmLoading] = useState(false);
  const [osmSuccessMsg, setOsmSuccessMsg] = useState<string | null>(null);
  const [isSlideDrawerOpen, setIsSlideDrawerOpen] = useState(false);

  const handleGeocode = async (customQuery?: string) => {
    try {
      setLoading(true);
      setError(null);
      setOsmSuccessMsg(null);

      const targetQ = customQuery || query;
      let res;
      if (mode === 'search' || customQuery) {
        if (!targetQ.trim()) return;
        res = await api.searchLocation(targetQ);
      } else {
        res = await api.createPointBuffer(lat, lon, radiusKm);
      }

      setStudyArea(res);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Geocoding failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleFetchLiveOsmAndGrid = async () => {
    if (!studyArea) return;
    try {
      setFetchOsmLoading(true);
      setError(null);
      setOsmSuccessMsg(null);

      // 1. Fetch OSM features
      const osmRes = await api.fetchOSM(['Hospital', 'School', 'Bus Stop'], true);
      setOsmStatus(osmRes);

      // 2. Generate initial 1km spatial grid
      const gridRes = await api.createGrid(1000);
      setGridSummary(gridRes);

      const totalHosp = osmRes.counts['Hospital'] || 0;
      const totalSch = osmRes.counts['School'] || 0;
      const totalBus = osmRes.counts['Bus Stop'] || 0;

      setOsmSuccessMsg(
        `Successfully retrieved ${totalHosp} Hospitals, ${totalSch} Schools, and ${totalBus} Transit nodes from OpenStreetMap. 1km analysis grid created with ${gridRes.total_cells} cells.`
      );
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'OSM data retrieval failed.');
    } finally {
      setFetchOsmLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-400 uppercase tracking-wider">
            <MapPin className="h-3.5 w-3.5" />
            <span>Step 1 of 10</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
            Study Area &amp; Sliding Location Selector
          </h2>
          <p className="text-xs text-slate-400 mt-1 max-w-2xl">
            Choose your geographical study boundary using the interactive radius sliders, coordinate controls, or OpenStreetMap place search.
          </p>
        </div>

        <button
          onClick={() => setIsSlideDrawerOpen(true)}
          className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-bold flex items-center space-x-2 shadow-md shadow-cyan-600/20 transition self-start sm:self-auto"
        >
          <Sliders className="h-4 w-4" />
          <span>Open Slide Drawer Picker</span>
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Input Card */}
        <div className="space-y-4">
          <div className="p-5 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-4 backdrop-blur-sm shadow-xl">
            {/* Mode Switcher */}
            <div className="flex rounded-xl bg-slate-950 p-1 border border-slate-800 text-xs">
              <button
                type="button"
                onClick={() => setMode('slider_radius')}
                className={`flex-1 py-1.5 rounded-lg font-semibold flex items-center justify-center space-x-1 transition ${
                  mode === 'slider_radius'
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                <Sliders className="h-3.5 w-3.5" />
                <span>Slider Radius Mode</span>
              </button>
              <button
                type="button"
                onClick={() => setMode('search')}
                className={`flex-1 py-1.5 rounded-lg font-semibold flex items-center justify-center space-x-1 transition ${
                  mode === 'search'
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                <Search className="h-3.5 w-3.5" />
                <span>City Search</span>
              </button>
            </div>

            {/* Slider Radius Controls */}
            {mode === 'slider_radius' ? (
              <div className="space-y-4 text-xs">
                {/* Radius Slider */}
                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                  <div className="flex justify-between items-center">
                    <span className="font-semibold text-slate-300 flex items-center space-x-1.5">
                      <Navigation className="h-3.5 w-3.5 text-cyan-400" />
                      <span>Study Area Radius</span>
                    </span>
                    <span className="font-mono text-cyan-300 font-bold bg-cyan-950 px-2 py-0.5 rounded border border-cyan-800">
                      {radiusKm} km
                    </span>
                  </div>
                  <input
                    type="range"
                    min="1"
                    max="30"
                    step="1"
                    value={radiusKm}
                    onChange={(e) => setRadiusKm(parseInt(e.target.value))}
                    className="w-full h-2 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-cyan-400"
                  />
                  <div className="flex justify-between text-[10px] text-slate-500 font-mono">
                    <span>1 km (Local)</span>
                    <span>15 km (District)</span>
                    <span>30 km (Metropolitan)</span>
                  </div>
                </div>

                {/* Coordinate Sliders */}
                <div className="p-3.5 rounded-xl bg-slate-950/80 border border-slate-800 space-y-3">
                  <div>
                    <div className="flex justify-between text-slate-300 font-semibold mb-1">
                      <span>Latitude</span>
                      <span className="font-mono text-cyan-400">{lat.toFixed(4)}&deg; N</span>
                    </div>
                    <input
                      type="range"
                      min="8.0"
                      max="15.0"
                      step="0.005"
                      value={lat}
                      onChange={(e) => setLat(parseFloat(e.target.value))}
                      className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-blue-500"
                    />
                  </div>

                  <div>
                    <div className="flex justify-between text-slate-300 font-semibold mb-1">
                      <span>Longitude</span>
                      <span className="font-mono text-cyan-400">{lon.toFixed(4)}&deg; E</span>
                    </div>
                    <input
                      type="range"
                      min="75.0"
                      max="82.0"
                      step="0.005"
                      value={lon}
                      onChange={(e) => setLon(parseFloat(e.target.value))}
                      className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-blue-500"
                    />
                  </div>
                </div>

                {/* Quick City Presets */}
                <div>
                  <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block mb-1.5">
                    Quick Preset City Points:
                  </span>
                  <div className="flex flex-wrap gap-1.5">
                    {PRESET_CITIES.map((c) => (
                      <button
                        key={c.name}
                        type="button"
                        onClick={() => {
                          setLat(c.lat);
                          setLon(c.lon);
                          setQuery(c.full);
                        }}
                        className={`text-[11px] px-2.5 py-1 rounded-lg border transition font-mono ${
                          Math.abs(lat - c.lat) < 0.05 && Math.abs(lon - c.lon) < 0.05
                            ? 'bg-blue-600/30 text-cyan-300 border-cyan-500/50'
                            : 'bg-slate-950 hover:bg-slate-800 text-slate-300 border-slate-800'
                        }`}
                      >
                        {c.name}
                      </button>
                    ))}
                  </div>
                </div>

                <button
                  type="button"
                  onClick={() => handleGeocode()}
                  disabled={loading}
                  className="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-blue-600/20 flex items-center justify-center space-x-2 transition"
                >
                  {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Navigation className="h-4 w-4" />}
                  <span>Generate Metric Buffer Area</span>
                </button>
              </div>
            ) : (
              <form onSubmit={(e) => { e.preventDefault(); handleGeocode(); }} className="space-y-3">
                <div>
                  <label className="text-xs font-semibold text-slate-300">City / District Query</label>
                  <div className="relative mt-1">
                    <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                    <input
                      type="text"
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                      placeholder="e.g. Trichy, Tamil Nadu, India"
                      className="w-full bg-slate-950 border border-slate-800 rounded-xl pl-9 pr-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-blue-600/20 flex items-center justify-center space-x-2 transition"
                >
                  {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Globe className="h-4 w-4" />}
                  <span>Resolve Boundary via OpenStreetMap</span>
                </button>
              </form>
            )}
          </div>

          {/* Action Step 2: Fetch Live OSM */}
          {studyArea && (
            <div className="p-5 rounded-2xl bg-gradient-to-br from-cyan-950/40 via-blue-950/20 to-slate-900 border border-cyan-500/30 space-y-3">
              <div className="flex items-center space-x-2 text-xs font-bold text-cyan-300">
                <Database className="h-4 w-4" />
                <span>Next: Ingest Live OSM Data</span>
              </div>
              <p className="text-xs text-slate-300 leading-relaxed">
                Retrieve real hospitals, schools, transit stops, and the road network for <b>{studyArea.label}</b>.
              </p>
              <button
                onClick={handleFetchLiveOsmAndGrid}
                disabled={fetchOsmLoading}
                className="w-full py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-cyan-600/20 flex items-center justify-center space-x-2 transition"
              >
                {fetchOsmLoading ? (
                  <RefreshCw className="h-4 w-4 animate-spin" />
                ) : (
                  <Database className="h-4 w-4" />
                )}
                <span>Fetch Live OSM Data &amp; Create Grid</span>
              </button>
            </div>
          )}

          {error && <ErrorState message={error} onRetry={() => handleGeocode()} />}

          {osmSuccessMsg && (
            <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs space-y-2">
              <div className="flex items-center space-x-2 font-bold text-emerald-200">
                <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                <span>OSM Ingestion &amp; Grid Ready</span>
              </div>
              <p className="text-[11px] text-emerald-400/90 leading-relaxed">{osmSuccessMsg}</p>
              <button
                onClick={() => setCurrentPage('accessibility')}
                className="w-full mt-2 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs flex items-center justify-center space-x-1 shadow-sm transition"
              >
                <span>Proceed to Accessibility Analysis</span>
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>
          )}
        </div>

        {/* Right Map View */}
        <div className="lg:col-span-2 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center space-x-2">
              <MapPin className="h-4 w-4 text-cyan-400" />
              <span>Boundary &amp; Radius Visualization</span>
            </h3>
            {studyArea && (
              <span className="text-xs font-mono text-cyan-400 bg-slate-900 px-2.5 py-1 rounded-lg border border-slate-800">
                Area: {studyArea.area_km2.toFixed(1)} km²
              </span>
            )}
          </div>

          <MapView
            center={studyArea?.center || [lat, lon]}
            boundaryGeoJson={studyArea?.boundary_geojson}
            height="480px"
          />
        </div>
      </div>

      {/* Slide Drawer */}
      <LocationSlideDrawer isOpen={isSlideDrawerOpen} onClose={() => setIsSlideDrawerOpen(false)} />
    </div>
  );
};
