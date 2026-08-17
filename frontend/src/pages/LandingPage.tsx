import React from 'react';
import { useApp } from '../context/AppContext';
import {
  MapPin, Sparkles, Navigation, Layers, ShieldCheck, ArrowRight,
  BarChart3, BrainCircuit, Activity, Database, CheckCircle, AlertTriangle
} from 'lucide-react';

export const LandingPage: React.FC = () => {
  const { setCurrentPage } = useApp();

  return (
    <div className="space-y-16 pb-20">
      {/* Hero Section */}
      <section className="relative pt-12 pb-16 px-4 sm:px-6 lg:px-8 max-w-6xl mx-auto text-center space-y-6">
        <div className="inline-flex items-center space-x-2 px-3 py-1.5 rounded-full bg-blue-500/10 border border-blue-500/30 text-blue-400 text-xs font-semibold">
          <Sparkles className="h-3.5 w-3.5 text-cyan-400" />
          <span>Real-World GIS &amp; AI Decision-Support Platform</span>
        </div>

        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-white leading-tight">
          Smarter Infrastructure Planning Through{' '}
          <span className="bg-gradient-to-r from-cyan-400 via-blue-400 to-indigo-400 bg-clip-text text-transparent">
            Geospatial Intelligence
          </span>
        </h1>

        <p className="max-w-3xl mx-auto text-sm sm:text-base text-slate-400 leading-relaxed">
          Analyze real-world public service accessibility, identify underserved communities
          (&ldquo;Service Shadows&rdquo;), and discover evidence-based candidate locations for future
          hospitals, schools, and transit infrastructure using live OpenStreetMap data and explainable spatial models.
        </p>

        {/* CTA Action Buttons */}
        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
          <button
            onClick={() => setCurrentPage('location')}
            className="w-full sm:w-auto px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-bold text-sm shadow-lg shadow-blue-600/30 flex items-center justify-center space-x-2 transition"
          >
            <span>START ANALYSIS</span>
            <ArrowRight className="h-4 w-4" />
          </button>
          <button
            onClick={() => setCurrentPage('interactive_map')}
            className="w-full sm:w-auto px-6 py-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold text-sm border border-slate-700 flex items-center justify-center space-x-2 transition"
          >
            <Layers className="h-4 w-4 text-cyan-400" />
            <span>EXPLORE GIS MAP</span>
          </button>
        </div>

        {/* Real Data Guarantee Banner */}
        <div className="pt-6 max-w-xl mx-auto">
          <div className="p-3 rounded-xl bg-slate-900/80 border border-slate-800 text-xs text-slate-400 flex items-center justify-center space-x-2">
            <ShieldCheck className="h-4 w-4 text-emerald-400 shrink-0" />
            <span>
              <b>Real Data Only:</b> Backed by live OpenStreetMap API queries &amp; metric network analysis.
            </span>
          </div>
        </div>
      </section>

      {/* 3 Pillar Capabilities */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm space-y-3">
          <div className="w-10 h-10 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center justify-center text-rose-400">
            <AlertTriangle className="h-5 w-5" />
          </div>
          <h3 className="text-base font-bold text-slate-100">Service Shadow Detection</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            Identifies spatial zones with severe deficits in healthcare, education, or public transit access based on actual road network routing distances.
          </p>
        </div>

        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm space-y-3">
          <div className="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-400">
            <Navigation className="h-5 w-5" />
          </div>
          <h3 className="text-base font-bold text-slate-100">Candidate Site Ranking</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            Evaluates potentially suitable candidate infrastructure sites using spatial suitability scoring, coverage buffers, and separation distances.
          </p>
        </div>

        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 backdrop-blur-sm space-y-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-500/10 border border-indigo-500/30 flex items-center justify-center text-indigo-400">
            <BrainCircuit className="h-5 w-5" />
          </div>
          <h3 className="text-base font-bold text-slate-100">Explainable AI &amp; Simulation</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            Offers clear rule-based and ML feature contribution breakdowns, plus interactive What-If scenario simulations before hypothetical facility placement.
          </p>
        </div>
      </section>

      {/* Analysis Pipeline Workflow */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        <div className="text-center space-y-2">
          <h2 className="text-2xl font-extrabold text-slate-100">Analytical Workflow Architecture</h2>
          <p className="text-xs text-slate-400 max-w-xl mx-auto">
            From raw OpenStreetMap ingestion to spatial metric modeling, shadow detection, and decision support.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { step: '01', title: 'Study Boundary', desc: 'Geocode administrative polygon or point buffer.' },
            { step: '02', title: 'Live OSM Features', desc: 'Query real hospitals, schools, transit & roads.' },
            { step: '03', title: 'Grid Accessibility', desc: 'Metric UTM projection & Dijkstra shortest paths.' },
            { step: '04', title: 'Deficit Scoring', desc: 'Classify shadows & rank candidate sites.' },
          ].map((item, idx) => (
            <div key={idx} className="p-5 rounded-xl bg-slate-900/40 border border-slate-800/80 space-y-2">
              <span className="text-xl font-black font-mono text-cyan-400">{item.step}</span>
              <h4 className="text-sm font-bold text-slate-200">{item.title}</h4>
              <p className="text-xs text-slate-400">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Disclaimer & Limitations */}
      <section className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="p-6 rounded-2xl bg-amber-500/5 border border-amber-500/20 space-y-2">
          <div className="flex items-center space-x-2 font-bold text-amber-300 text-xs">
            <AlertTriangle className="h-4 w-4" />
            <span>Decision Support &amp; Statutory Disclaimer</span>
          </div>
          <p className="text-xs text-slate-400 leading-relaxed">
            GeoInsight AI provides analytical decision support. Recommended candidate locations represent
            mathematical and geometric spatial suitability. They do not constitute legal title verification, statutory zoning clearance,
            environmental clearance, or construction permission. Authoritative physical verification is required before capital deployment.
          </p>
        </div>
      </section>
    </div>
  );
};
