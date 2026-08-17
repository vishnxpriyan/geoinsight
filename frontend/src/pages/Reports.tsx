import React from 'react';
import { useApp } from '../context/AppContext';
import { api } from '../services/api';
import {
  FileText, Download, CheckCircle2, AlertTriangle,
  Building, MapPin, Gauge, Layers, ShieldCheck
} from 'lucide-react';

export const Reports: React.FC = () => {
  const {
    studyArea, osmStatus, gridSummary, accessibility,
    shadowSummary, population, recommendations, mlResult
  } = useApp();

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <div className="flex items-center space-x-2 text-xs font-semibold text-cyan-400 uppercase tracking-wider">
          <FileText className="h-3.5 w-3.5" />
          <span>Executive Deliverables</span>
        </div>
        <h2 className="text-xl sm:text-2xl font-black text-white mt-1">
          Reports &amp; Multi-Format Data Downloads
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          Export full geospatial calculation bundles, executive ReportLab PDF briefings, CSV spreadsheets, and GeoJSON layers.
        </p>
      </div>

      {/* Download Action Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* PDF Report */}
        <div className="p-5 rounded-2xl bg-gradient-to-br from-blue-950/40 via-slate-900 to-slate-900 border border-blue-500/30 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-blue-500/10 border border-blue-500/30 flex items-center justify-center text-cyan-400">
            <FileText className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white">Executive PDF Report</h3>
            <p className="text-[11px] text-slate-400 mt-1">
              Formatted briefing document with KPIs, facility counts, and disclaimers.
            </p>
          </div>
          <a
            href={api.getDownloadPdfUrl()}
            target="_blank"
            rel="noreferrer"
            className="w-full py-2 px-3 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold flex items-center justify-center space-x-1.5 shadow-md shadow-blue-600/20 transition"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Download PDF Report</span>
          </a>
        </div>

        {/* Grid Attributes CSV */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
            <Download className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white">Analysis Grid (CSV)</h3>
            <p className="text-[11px] text-slate-400 mt-1">
              Tabular spreadsheet of all cells, network distances, and classifications.
            </p>
          </div>
          <a
            href={api.getDownloadGridCsvUrl()}
            target="_blank"
            rel="noreferrer"
            className="w-full py-2 px-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center justify-center space-x-1.5 border border-slate-700 transition"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Download Grid CSV</span>
          </a>
        </div>

        {/* Candidate Sites CSV */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-amber-500/10 border border-amber-500/30 flex items-center justify-center text-amber-400">
            <Download className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white">Candidate Sites (CSV)</h3>
            <p className="text-[11px] text-slate-400 mt-1">
              Ranked candidate infrastructure coordinates, suitability scores &amp; reasons.
            </p>
          </div>
          <a
            href={api.getDownloadCandidatesCsvUrl()}
            target="_blank"
            rel="noreferrer"
            className="w-full py-2 px-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center justify-center space-x-1.5 border border-slate-700 transition"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Download Sites CSV</span>
          </a>
        </div>

        {/* Complete GeoJSON */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-500/10 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <Layers className="h-5 w-5" />
          </div>
          <div>
            <h3 className="text-sm font-bold text-white">Spatial GeoJSON Layer</h3>
            <p className="text-[11px] text-slate-400 mt-1">
              GIS-ready vector format compatible with QGIS, ArcGIS, and Mapbox.
            </p>
          </div>
          <a
            href={api.getDownloadGeoJsonUrl()}
            target="_blank"
            rel="noreferrer"
            className="w-full py-2 px-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold flex items-center justify-center space-x-1.5 border border-slate-700 transition"
          >
            <Download className="h-3.5 w-3.5" />
            <span>Download GeoJSON</span>
          </a>
        </div>
      </div>

      {/* Project Executive Summary Box */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
        <h3 className="text-sm font-bold text-slate-200">Current Session Summary Snapshot</h3>

        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-xs font-mono">
          <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800/80">
            <span className="text-slate-500 font-sans block text-[11px]">Study Area</span>
            <span className="font-bold text-white truncate block">{studyArea?.label || 'None'}</span>
          </div>
          <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800/80">
            <span className="text-slate-500 font-sans block text-[11px]">Total Cells</span>
            <span className="font-bold text-cyan-400">{gridSummary?.total_cells ?? 0}</span>
          </div>
          <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800/80">
            <span className="text-slate-500 font-sans block text-[11px]">Service Shadows</span>
            <span className="font-bold text-rose-400">{shadowSummary?.shadow_count ?? 0}</span>
          </div>
          <div className="p-3 rounded-xl bg-slate-950/80 border border-slate-800/80">
            <span className="text-slate-500 font-sans block text-[11px]">Candidate Sites</span>
            <span className="font-bold text-amber-400">{recommendations?.candidate_count ?? 0}</span>
          </div>
        </div>
      </div>

      {/* Legal & Regulatory Disclaimer */}
      <div className="p-5 rounded-2xl bg-slate-900/40 border border-slate-800/80 text-xs text-slate-400 space-y-2">
        <div className="flex items-center space-x-2 text-slate-300 font-bold">
          <ShieldCheck className="h-4 w-4 text-cyan-400" />
          <span>Statutory Validation &amp; Academic Integrity Standard</span>
        </div>
        <p className="text-[11px] leading-relaxed text-slate-400">
          This report is produced via authentic geospatial analysis over OpenStreetMap data and user datasets.
          Candidate infrastructure recommendations are spatial decision-support indicators.
          Physical boundary demarcations, legal title deed validation, environmental impact assessments,
          and statutory zoning permits must be independently confirmed through authoritative municipal authorities.
        </p>
      </div>
    </div>
  );
};
