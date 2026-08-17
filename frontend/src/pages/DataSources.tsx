import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { StatusBadge } from '../components/StatusBadge';
import { FileUploader } from '../components/FileUploader';
import { api } from '../services/api';
import {
  Database, RefreshCw, Layers, FileSpreadsheet,
  CheckCircle2, AlertTriangle, Building, Users, Navigation
} from 'lucide-react';

export const DataSources: React.FC = () => {
  const {
    studyArea, osmStatus, setOsmStatus, datasets, refreshDatasets, setCurrentPage
  } = useApp();

  const [refreshLoading, setRefreshLoading] = useState(false);
  const [activeUploadTab, setActiveUploadTab] = useState<'population' | 'land' | 'ml_training'>('population');

  const handleRefreshOSM = async () => {
    if (!studyArea) return;
    try {
      setRefreshLoading(true);
      const res = await api.fetchOSM(['Hospital', 'School', 'Bus Stop'], true);
      setOsmStatus(res);
    } catch (e) {
      console.error(e);
    } finally {
      setRefreshLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-400 uppercase tracking-wider">
            <Database className="h-3.5 w-3.5" />
            <span>Step 2 of 10</span>
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
            Data Source Management
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Review active OpenStreetMap live layers, coordinate reference systems, and upload authoritative municipal datasets.
          </p>
        </div>

        {studyArea && (
          <button
            onClick={handleRefreshOSM}
            disabled={refreshLoading}
            className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-semibold flex items-center space-x-2 transition"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${refreshLoading ? 'animate-spin' : ''}`} />
            <span>REFRESH LIVE OSM DATA</span>
          </button>
        )}
      </div>

      {/* Primary Data Inventory Table */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm space-y-4">
        <h3 className="text-sm font-bold text-slate-200">Active Geospatial Datasets</h3>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs text-slate-300">
            <thead className="bg-slate-950 text-[11px] uppercase tracking-wider text-slate-400 border-b border-slate-800">
              <tr>
                <th className="px-4 py-3">Dataset Name</th>
                <th className="px-4 py-3">Source Type</th>
                <th className="px-4 py-3">Records</th>
                <th className="px-4 py-3">Geometry</th>
                <th className="px-4 py-3">CRS</th>
                <th className="px-4 py-3">Timestamp / Freshness</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {/* Study Area Boundary */}
              <tr>
                <td className="px-4 py-3 font-sans font-semibold text-white">Study Boundary Polygon</td>
                <td className="px-4 py-3 font-sans text-slate-400">OpenStreetMap / Nominatim</td>
                <td className="px-4 py-3">{studyArea ? '1 Polygon' : '0'}</td>
                <td className="px-4 py-3">MultiPolygon</td>
                <td className="px-4 py-3">EPSG:4326</td>
                <td className="px-4 py-3 font-sans">{studyArea?.timestamp || 'Awaiting Selection'}</td>
                <td className="px-4 py-3"><StatusBadge status={studyArea ? 'Loaded' : 'Not provided'} /></td>
              </tr>

              {/* Hospitals */}
              <tr>
                <td className="px-4 py-3 font-sans font-semibold text-white">🏥 Hospitals &amp; Clinics</td>
                <td className="px-4 py-3 font-sans text-slate-400">OpenStreetMap Overpass API</td>
                <td className="px-4 py-3">{osmStatus?.counts?.['Hospital'] ?? '--'}</td>
                <td className="px-4 py-3">Point / Polygon</td>
                <td className="px-4 py-3">EPSG:4326</td>
                <td className="px-4 py-3 font-sans">{osmStatus?.retrieved_at || 'Not loaded'}</td>
                <td className="px-4 py-3"><StatusBadge status={osmStatus?.counts?.['Hospital'] !== undefined ? 'Loaded' : 'Not provided'} /></td>
              </tr>

              {/* Schools */}
              <tr>
                <td className="px-4 py-3 font-sans font-semibold text-white">🏫 Schools &amp; Educational Inst.</td>
                <td className="px-4 py-3 font-sans text-slate-400">OpenStreetMap Overpass API</td>
                <td className="px-4 py-3">{osmStatus?.counts?.['School'] ?? '--'}</td>
                <td className="px-4 py-3">Point / Polygon</td>
                <td className="px-4 py-3">EPSG:4326</td>
                <td className="px-4 py-3 font-sans">{osmStatus?.retrieved_at || 'Not loaded'}</td>
                <td className="px-4 py-3"><StatusBadge status={osmStatus?.counts?.['School'] !== undefined ? 'Loaded' : 'Not provided'} /></td>
              </tr>

              {/* Bus Stops */}
              <tr>
                <td className="px-4 py-3 font-sans font-semibold text-white">🚌 Public Bus / Transit Stops</td>
                <td className="px-4 py-3 font-sans text-slate-400">OpenStreetMap Overpass API</td>
                <td className="px-4 py-3">{osmStatus?.counts?.['Bus Stop'] ?? '--'}</td>
                <td className="px-4 py-3">Point / Platform</td>
                <td className="px-4 py-3">EPSG:4326</td>
                <td className="px-4 py-3 font-sans">{osmStatus?.retrieved_at || 'Not loaded'}</td>
                <td className="px-4 py-3"><StatusBadge status={osmStatus?.counts?.['Bus Stop'] !== undefined ? 'Loaded' : 'Not provided'} /></td>
              </tr>

              {/* Road Network */}
              <tr>
                <td className="px-4 py-3 font-sans font-semibold text-white">🛣️ Drivable Road Network</td>
                <td className="px-4 py-3 font-sans text-slate-400">OSMnx / NetworkX Topology</td>
                <td className="px-4 py-3">
                  {osmStatus?.road_nodes_count ? `${osmStatus.road_nodes_count} nodes, ${osmStatus.road_edges_count} edges` : '--'}
                </td>
                <td className="px-4 py-3">Graph / LineString</td>
                <td className="px-4 py-3">EPSG:4326</td>
                <td className="px-4 py-3 font-sans">{osmStatus?.retrieved_at || 'Not loaded'}</td>
                <td className="px-4 py-3"><StatusBadge status={osmStatus?.road_network_loaded ? 'Loaded' : 'Not provided'} /></td>
              </tr>

              {/* User Uploaded Datasets */}
              {datasets.map((ds) => (
                <tr key={ds.id}>
                  <td className="px-4 py-3 font-sans font-semibold text-cyan-300">{ds.name}</td>
                  <td className="px-4 py-3 font-sans text-slate-400">User Upload ({ds.type})</td>
                  <td className="px-4 py-3">{ds.records}</td>
                  <td className="px-4 py-3">{ds.is_spatial ? 'Spatial Feature' : 'Tabular'}</td>
                  <td className="px-4 py-3">{ds.crs || 'EPSG:4326'}</td>
                  <td className="px-4 py-3 font-sans">{ds.uploaded_at}</td>
                  <td className="px-4 py-3"><StatusBadge status={ds.is_valid ? 'Valid' : 'Warning'} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Dataset Upload Area */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h3 className="text-sm font-bold text-slate-200">Upload Additional Real Datasets</h3>
          <div className="flex rounded-xl bg-slate-950 p-1 border border-slate-800 text-xs">
            <button
              onClick={() => setActiveUploadTab('population')}
              className={`px-3 py-1 rounded-lg font-semibold transition ${
                activeUploadTab === 'population' ? 'bg-blue-600 text-white' : 'text-slate-400'
              }`}
            >
              Population Data
            </button>
            <button
              onClick={() => setActiveUploadTab('land')}
              className={`px-3 py-1 rounded-lg font-semibold transition ${
                activeUploadTab === 'land' ? 'bg-blue-600 text-white' : 'text-slate-400'
              }`}
            >
              Land Parcels / Zoning
            </button>
            <button
              onClick={() => setActiveUploadTab('ml_training')}
              className={`px-3 py-1 rounded-lg font-semibold transition ${
                activeUploadTab === 'ml_training' ? 'bg-blue-600 text-white' : 'text-slate-400'
              }`}
            >
              ML Training Set
            </button>
          </div>
        </div>

        {activeUploadTab === 'population' && (
          <FileUploader
            datasetType="population"
            title="Upload Population Dataset (CSV, GeoJSON, Excel)"
            description="Upload ward-level population counts or point census clusters with coordinates to allocate population onto grid cells."
          />
        )}

        {activeUploadTab === 'land' && (
          <FileUploader
            datasetType="land"
            title="Upload Land Parcels / Zoning Geometries (GeoJSON, GeoPackage)"
            description="Upload municipal zoning or land parcel boundaries to refine candidate recommendations. (System marks as 'Potentially Suitable Candidate Site')."
          />
        )}

        {activeUploadTab === 'ml_training' && (
          <FileUploader
            datasetType="ml_training"
            title="Upload Labelled ML Training Data (CSV, Excel)"
            description="Upload labelled historical training records containing numeric distance/population features and target classifications."
          />
        )}
      </div>
    </div>
  );
};
