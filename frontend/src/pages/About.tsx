import React from 'react';
import {
  Info, Compass, BrainCircuit, Route, Grid, ShieldCheck,
  Cpu, FileCode, CheckCircle2, AlertTriangle
} from 'lucide-react';

export const About: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto space-y-10 pb-16">
      {/* Title */}
      <div className="text-center space-y-3">
        <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-semibold">
          <Info className="h-3.5 w-3.5 text-cyan-400" />
          <span>Final-Year Engineering Capstone Project</span>
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold text-white">
          GeoInsight AI Methodology &amp; Mathematical Architecture
        </h1>
        <p className="text-xs sm:text-sm text-slate-400 max-w-2xl mx-auto">
          An AI-powered public service accessibility intelligence and infrastructure decision-support platform.
        </p>
      </div>

      {/* Problem Statement & Objectives */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-3 backdrop-blur-sm">
        <h3 className="text-base font-bold text-white flex items-center space-x-2">
          <Compass className="h-5 w-5 text-cyan-400" />
          <span>Problem Statement &amp; Motivation</span>
        </h3>
        <p className="text-xs text-slate-300 leading-relaxed">
          Rapid urban expansion and uneven regional development often create underserved geographical enclaves
          where citizens face excessive travel times to reach essential services like emergency hospitals, schools, and transit.
          GeoInsight AI eliminates subjective guesswork by replacing manual surveying with automated, reproducible GIS network routing,
          multi-criteria spatial modeling, and explainable AI.
        </p>
      </div>

      {/* Academic Methodology Pipeline */}
      <div className="space-y-4">
        <h3 className="text-base font-bold text-white flex items-center space-x-2">
          <Route className="h-5 w-5 text-indigo-400" />
          <span>End-to-End Computational Pipeline</span>
        </h3>

        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 text-xs font-mono backdrop-blur-sm">
          <div className="space-y-2 text-slate-300">
            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
              <span className="text-cyan-400 font-bold">1. Boundary Geocoding:</span> Resolves administrative polygon in EPSG:4326.
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
              <span className="text-cyan-400 font-bold">2. Feature Extraction:</span> Ingests live OSM tags (`amenity=hospital`, `amenity=school`, `highway=bus_stop`).
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
              <span className="text-cyan-400 font-bold">3. Metric Grid Generation:</span> Dynamic local UTM zone projection (`estimate_utm_crs`), regular polygon tessellation, and boundary clipping.
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
              <span className="text-cyan-400 font-bold">4. Network Routing:</span> Drivable graph extraction with OSMnx &amp; single-source Dijkstra shortest path calculation.
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
              <span className="text-cyan-400 font-bold">5. Multi-Criteria Scoring:</span> Normalized weighted linear combination across healthcare, education, and transit.
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
              <span className="text-cyan-400 font-bold">6. Service Shadow Detection:</span> Rule-based threshold classification with natural-language reasoning.
            </div>
            <div className="p-2.5 rounded-lg bg-slate-950 border border-slate-800">
              <span className="text-cyan-400 font-bold">7. Candidate Site Recommendation:</span> Deficit gap analysis and spatial suitability ranking.
            </div>
          </div>
        </div>
      </div>

      {/* Mathematical Formulations */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-4 backdrop-blur-sm">
        <h3 className="text-base font-bold text-white flex items-center space-x-2">
          <Cpu className="h-5 w-5 text-emerald-400" />
          <span>Core Mathematical Formulations</span>
        </h3>

        <div className="space-y-3 text-xs">
          <div className="p-4 rounded-xl bg-slate-950 border border-slate-800/80 space-y-1">
            <span className="font-bold text-slate-200">Normalized Accessibility Index:</span>
            <p className="font-mono text-cyan-300 text-[11px]">
              Accessibility_Score = &Sigma; [ Weight_i &times; ( 1 - Distance_i / MaxDistance_i ) ] &times; 100
            </p>
            <p className="text-[11px] text-slate-400 font-sans">
              where Distance_i represents the shortest network distance from grid centroid to the nearest facility of type i, and Weight_i is the normalized service weight.
            </p>
          </div>

          <div className="p-4 rounded-xl bg-slate-950 border border-slate-800/80 space-y-1">
            <span className="font-bold text-slate-200">Candidate Site Suitability Score:</span>
            <p className="font-mono text-cyan-300 text-[11px]">
              Suitability = [ 0.50 &times; ( 1 - ShadowDist / MaxShadowDist ) + 0.30 &times; ( FacilityDist / MaxFacilityDist ) + 0.20 &times; ( Coverage / MaxCoverage ) ] &times; 100
            </p>
            <p className="text-[11px] text-slate-400 font-sans">
              Balances proximity to deficit shadows (50%), separation from existing facilities (30%), and shadow cluster coverage (20%).
            </p>
          </div>
        </div>
      </div>

      {/* Tech Stack */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-3 backdrop-blur-sm">
        <h3 className="text-base font-bold text-white flex items-center space-x-2">
          <FileCode className="h-5 w-5 text-blue-400" />
          <span>Technology Stack Architecture</span>
        </h3>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
            <span className="text-slate-400 block text-[10px] uppercase font-bold">Backend</span>
            <span className="font-bold text-white font-mono">FastAPI</span>
          </div>
          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
            <span className="text-slate-400 block text-[10px] uppercase font-bold">GIS Engine</span>
            <span className="font-bold text-cyan-400 font-mono">GeoPandas / PyProj</span>
          </div>
          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
            <span className="text-slate-400 block text-[10px] uppercase font-bold">Network Routing</span>
            <span className="font-bold text-indigo-400 font-mono">OSMnx / NetworkX</span>
          </div>
          <div className="p-3 rounded-xl bg-slate-950 border border-slate-800">
            <span className="text-slate-400 block text-[10px] uppercase font-bold">Frontend UI</span>
            <span className="font-bold text-emerald-400 font-mono">React / Leaflet</span>
          </div>
        </div>
      </div>
    </div>
  );
};
