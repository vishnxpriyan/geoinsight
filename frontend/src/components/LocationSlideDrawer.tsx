import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import {
  X, MapPin, Search, Navigation, Sliders, Database,
  ArrowRight, RefreshCw, CheckCircle2, Globe, Compass, Sparkles
} from 'lucide-react';

interface LocationSlideDrawerProps {
  isOpen: boolean;
  onClose: () => void;
}

const PRESET_CITIES = [
  { name: 'Trichy', full: 'Trichy, Tamil Nadu, India', lat: 10.7905, lon: 78.7047, tag: 'District HQ' },
  { name: 'Chennai', full: 'Chennai, Tamil Nadu, India', lat: 13.0827, lon: 80.2707, tag: 'Metro' },
  { name: 'Coimbatore', full: 'Coimbatore, Tamil Nadu, India', lat: 11.0168, lon: 76.9558, tag: 'Urban Tier-1' },
  { name: 'Madurai', full: 'Madurai, Tamil Nadu, India', lat: 9.9252, lon: 78.1198, tag: 'Heritage Center' },
  { name: 'Bengaluru', full: 'Bengaluru, Karnataka, India', lat: 12.9716, lon: 77.5946, tag: 'Smart Tech Hub' },
];

export const LocationSlideDrawer: React.FC<LocationSlideDrawerProps> = ({ isOpen, onClose }) => {
  const {
    studyArea, setStudyArea, setOsmStatus, setGridSummary, setCurrentPage
  } = useApp();

  const [activeTab, setActiveTab] = useState<'search' | 'slider_radius'>('search');
  const [query, setQuery] = useState('Trichy, Tamil Nadu, India');
  const [lat, setLat] = useState(10.7905);
  const [lon, setLon] = useState(78.7047);
  const [radiusKm, setRadiusKm] = useState(8);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successInfo, setSuccessInfo] = useState<string | null>(null);
  const [fetchOsmLoading, setFetchOsmLoading] = useState(false);

  if (!isOpen) return null;

  const handleGeocodeSearch = async (targetQuery?: string) => {
    const q = targetQuery || query;
    if (!q.trim()) return;

    try {
      setLoading(true);
      setError(null);
      setSuccessInfo(null);

      const res = await api.searchLocation(q);
      setStudyArea(res);
      setSuccessInfo(`Resolved administrative boundary: ${res.label} (${res.area_km2.toFixed(1)} km²)`);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Geocoding failed. Try a broader city query.');
    } finally {
      setLoading(false);
    }
  };

  const handleBufferRadius = async () => {
    try {
      setLoading(true);
      setError(null);
      setSuccessInfo(null);

      const res = await api.createPointBuffer(lat, lon, radiusKm);
      setStudyArea(res);
      setSuccessInfo(`Generated ${radiusKm} km geodesic buffer area: ${res.area_km2.toFixed(1)} km²`);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Failed to create buffer.');
    } finally {
      setLoading(false);
    }
  };

  const handleFetchOsmAndGrid = async () => {
    if (!studyArea) return;
    try {
      setFetchOsmLoading(true);
      setError(null);

      const osmRes = await api.fetchOSM(['Hospital', 'School', 'Bus Stop'], true);
      setOsmStatus(osmRes);

      const gridRes = await api.createGrid(1000);
      setGridSummary(gridRes);

      setSuccessInfo(
        `Loaded ${osmRes.counts['Hospital'] || 0} Hospitals, ${osmRes.counts['School'] || 0} Schools, ${osmRes.counts['Bus Stop'] || 0} Bus Stops and created 1km Grid (${gridRes.total_cells} cells).`
      );
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'OSM ingestion failed.');
    } finally {
      setFetchOsmLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 overflow-hidden flex justify-end">
      {/* Backdrop */}
      <div
        onClick={onClose}
        className="fixed inset-0 bg-slate-950/80 backdrop-blur-sm transition-opacity animate-in fade-in duration-200"
      />

      {/* Sliding Sheet Panel */}
      <div className="relative w-full max-w-md bg-slate-900/95 border-l border-slate-800 shadow-2xl z-10 flex flex-col h-full overflow-y-auto animate-in slide-in-from-right duration-300">
        {/* Header */}
        <div className="p-5 border-b border-slate-800 flex items-center justify-between bg-slate-950/80 sticky top-0 z-10 backdrop-blur-md">
          <div className="flex items-center space-x-2">
            <div className="p-2 rounded-lg bg-blue-500/10 border border-blue-500/30 text-cyan-400">
              <Compass className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-sm font-extrabold text-white">Study Location Selector</h3>
              <p className="text-[11px] text-slate-400">Slide &amp; choose study area boundary</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Content Body */}
        <div className="p-5 space-y-5 flex-1">
          {/* Mode Switcher */}
          <div className="flex rounded-xl bg-slate-950 p-1 border border-slate-800 text-xs">
            <button
              onClick={() => setActiveTab('search')}
              className={`flex-1 py-2 rounded-lg font-semibold flex items-center justify-center space-x-1.5 transition ${
                activeTab === 'search'
                  ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Search className="h-3.5 w-3.5" />
              <span>City Search</span>
            </button>
            <button
              onClick={() => setActiveTab('slider_radius')}
              className={`flex-1 py-2 rounded-lg font-semibold flex items-center justify-center space-x-1.5 transition ${
                activeTab === 'slider_radius'
                  ? 'bg-blue-600 text-white shadow-md shadow-blue-600/30'
                  : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Sliders className="h-3.5 w-3.5" />
              <span>Slide Radius &amp; Lat/Lon</span>
            </button>
          </div>

          {/* Tab 1: Search & Quick Presets */}
          {activeTab === 'search' && (
            <div className="space-y-4">
              <div>
                <label className="text-xs font-semibold text-slate-300 block mb-1.5">
                  Search Administrative Boundary
                </label>
                <div className="relative">
                  <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-500" />
                  <input
                    type="text"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="e.g. Trichy, Tamil Nadu, India"
                    className="w-full bg-slate-950 border border-slate-800 rounded-xl pl-9 pr-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-cyan-500"
                  />
                </div>
              </div>

              <button
                onClick={() => handleGeocodeSearch()}
                disabled={loading}
                className="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-blue-600/20 flex items-center justify-center space-x-2 transition"
              >
                {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Globe className="h-4 w-4" />}
                <span>Resolve Boundary via OpenStreetMap</span>
              </button>

              {/* Quick Preset Location Cards */}
              <div className="space-y-2 pt-2 border-t border-slate-800/80">
                <span className="text-[11px] font-bold text-slate-400 uppercase tracking-wider block">
                  Quick Preset Locations:
                </span>
                <div className="grid grid-cols-1 gap-2">
                  {PRESET_CITIES.map((city) => (
                    <div
                      key={city.name}
                      onClick={() => {
                        setQuery(city.full);
                        setLat(city.lat);
                        setLon(city.lon);
                        handleGeocodeSearch(city.full);
                      }}
                      className="p-2.5 rounded-xl bg-slate-950/70 hover:bg-slate-800/60 border border-slate-800/80 hover:border-cyan-500/40 cursor-pointer flex items-center justify-between transition group"
                    >
                      <div className="flex items-center space-x-2.5">
                        <MapPin className="h-4 w-4 text-cyan-400 group-hover:scale-110 transition-transform" />
                        <div>
                          <div className="text-xs font-bold text-slate-200">{city.name}</div>
                          <div className="text-[10px] text-slate-500">{city.tag}</div>
                        </div>
                      </div>
                      <span className="text-[10px] font-mono text-slate-400 bg-slate-900 px-2 py-0.5 rounded border border-slate-800">
                        {city.lat}, {city.lon}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Tab 2: Sliding Radius & Coordinates */}
          {activeTab === 'slider_radius' && (
            <div className="space-y-4">
              {/* Radius Slider */}
              <div className="p-4 rounded-xl bg-slate-950/80 border border-slate-800 space-y-2">
                <div className="flex justify-between items-center text-xs">
                  <span className="font-semibold text-slate-300 flex items-center space-x-1.5">
                    <Navigation className="h-3.5 w-3.5 text-cyan-400" />
                    <span>Study Area Radius</span>
                  </span>
                  <span className="font-mono text-cyan-300 font-bold bg-cyan-950/80 px-2 py-0.5 rounded border border-cyan-800">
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
                  <span>1 km (Neighborhood)</span>
                  <span>15 km</span>
                  <span>30 km (Metropolitan)</span>
                </div>
              </div>

              {/* Coordinates Slider & Number Input */}
              <div className="space-y-3 p-4 rounded-xl bg-slate-950/80 border border-slate-800 text-xs">
                <div>
                  <div className="flex justify-between text-slate-300 font-semibold mb-1">
                    <span>Latitude (WGS84)</span>
                    <span className="font-mono text-cyan-400">{lat.toFixed(4)}&deg; N</span>
                  </div>
                  <input
                    type="range"
                    min="8.0"
                    max="15.0"
                    step="0.01"
                    value={lat}
                    onChange={(e) => setLat(parseFloat(e.target.value))}
                    className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-blue-500"
                  />
                </div>

                <div>
                  <div className="flex justify-between text-slate-300 font-semibold mb-1">
                    <span>Longitude (WGS84)</span>
                    <span className="font-mono text-cyan-400">{lon.toFixed(4)}&deg; E</span>
                  </div>
                  <input
                    type="range"
                    min="75.0"
                    max="82.0"
                    step="0.01"
                    value={lon}
                    onChange={(e) => setLon(parseFloat(e.target.value))}
                    className="w-full h-1.5 bg-slate-900 rounded-lg appearance-none cursor-pointer accent-blue-500"
                  />
                </div>
              </div>

              <button
                onClick={handleBufferRadius}
                disabled={loading}
                className="w-full py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 disabled:opacity-40 text-white text-xs font-bold shadow-md shadow-cyan-600/20 flex items-center justify-center space-x-2 transition"
              >
                {loading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Navigation className="h-4 w-4" />}
                <span>Generate Metric Radial Area</span>
              </button>
            </div>
          )}

          {/* Feedback messages */}
          {error && (
            <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-xs">
              {error}
            </div>
          )}

          {successInfo && (
            <div className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs space-y-1">
              <div className="flex items-center space-x-1.5 font-bold text-emerald-200">
                <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0" />
                <span>Boundary Active</span>
              </div>
              <p className="text-[11px] text-emerald-400/90 leading-relaxed">{successInfo}</p>
            </div>
          )}

          {/* Secondary Quick Action: Ingest OSM */}
          {studyArea && (
            <div className="p-4 rounded-xl bg-gradient-to-br from-blue-950/60 to-slate-900 border border-blue-500/30 space-y-2.5">
              <div className="flex items-center space-x-2 text-xs font-bold text-cyan-300">
                <Database className="h-4 w-4" />
                <span>Fetch Live OpenStreetMap POIs</span>
              </div>
              <p className="text-[11px] text-slate-300 leading-relaxed">
                Retrieve real hospitals, schools, transit stops, and build the drivable road network for this area.
              </p>
              <button
                onClick={handleFetchOsmAndGrid}
                disabled={fetchOsmLoading}
                className="w-full py-2 rounded-lg bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white text-xs font-bold flex items-center justify-center space-x-2 shadow-sm transition"
              >
                {fetchOsmLoading ? <RefreshCw className="h-4 w-4 animate-spin" /> : <Database className="h-4 w-4" />}
                <span>Fetch Live OSM Data</span>
              </button>
            </div>
          )}
        </div>

        {/* Footer Actions */}
        <div className="p-4 border-t border-slate-800 bg-slate-950/80 flex items-center justify-between sticky bottom-0">
          <button
            onClick={onClose}
            className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-medium transition"
          >
            Close Slide
          </button>

          {studyArea && (
            <button
              onClick={() => {
                onClose();
                setCurrentPage('dashboard');
              }}
              className="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold flex items-center space-x-1.5 shadow-sm transition"
            >
              <span>Apply to Dashboard</span>
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
