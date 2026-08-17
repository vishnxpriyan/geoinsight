import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { MapPin, Activity, Download, Layers, Sparkles, Sliders, ChevronDown } from 'lucide-react';
import { LocationSlideDrawer } from './LocationSlideDrawer';

export const Navbar: React.FC = () => {
  const { currentPage, setCurrentPage, studyArea, isBackendHealthy } = useApp();
  const [isSlideOpen, setIsSlideOpen] = useState(false);

  const navItems = [
    { id: 'dashboard', label: 'Dashboard' },
    { id: 'location', label: 'Study Area' },
    { id: 'accessibility', label: 'Accessibility' },
    { id: 'shadows', label: 'Service Shadows' },
    { id: 'recommendations', label: 'Candidate Sites' },
    { id: 'interactive_map', label: 'GIS Map' },
    { id: 'scenario', label: 'What-If Simulation' },
    { id: 'ml', label: 'Machine Learning' },
    { id: 'reports', label: 'Reports' },
    { id: 'about', label: 'Methodology' },
  ];

  return (
    <>
      <header className="bg-slate-900/90 backdrop-blur-md border-b border-slate-800 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            {/* Logo & Brand */}
            <div className="flex items-center space-x-3 cursor-pointer" onClick={() => setCurrentPage('landing')}>
              <img src="/logo.svg" alt="GeoInsight AI" className="h-9 w-9" />
              <div>
                <span className="text-xl font-extrabold tracking-tight bg-gradient-to-r from-cyan-400 via-blue-400 to-indigo-300 bg-clip-text text-transparent">
                  GeoInsight AI
                </span>
                <span className="hidden sm:inline-block ml-2 text-xs font-semibold px-2 py-0.5 rounded bg-blue-950/80 text-blue-300 border border-blue-800/60">
                  Decision Support
                </span>
              </div>
            </div>

            {/* Center Navigation Links */}
            <nav className="hidden lg:flex items-center space-x-1">
              {navItems.map((item) => (
                <button
                  key={item.id}
                  onClick={() => setCurrentPage(item.id)}
                  className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all ${
                    currentPage === item.id
                      ? 'bg-blue-600/20 text-cyan-300 border border-blue-500/30'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                  }`}
                >
                  {item.label}
                </button>
              ))}
            </nav>

            {/* Right Status & Location Slide Trigger */}
            <div className="flex items-center space-x-3">
              {/* Location Slide Drawer Trigger Pill */}
              <button
                onClick={() => setIsSlideOpen(true)}
                className="flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-slate-800/90 hover:bg-slate-700/90 border border-cyan-500/30 hover:border-cyan-400 text-xs font-semibold text-cyan-300 transition shadow-sm group"
                title="Open Location Slide Drawer"
              >
                <MapPin className="h-3.5 w-3.5 text-cyan-400 group-hover:scale-110 transition-transform" />
                <span className="truncate max-w-[150px]">
                  {studyArea ? studyArea.label.split(',')[0] : 'Slide Location'}
                </span>
                <ChevronDown className="h-3 w-3 opacity-60" />
              </button>

              {/* Backend Health Indicator */}
              <div className="hidden sm:flex items-center space-x-1.5 px-2.5 py-1 rounded-full bg-slate-800/80 border border-slate-700/60 text-xs">
                <span className={`h-2 w-2 rounded-full ${isBackendHealthy ? 'bg-emerald-400 animate-pulse' : 'bg-rose-500'}`} />
                <span className="text-slate-400 font-mono text-[11px]">
                  {isBackendHealthy ? 'API Active' : 'API Offline'}
                </span>
              </div>

              <button
                onClick={() => setCurrentPage('reports')}
                className="flex items-center space-x-1.5 bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white text-xs font-semibold px-3 py-1.5 rounded-lg shadow-sm shadow-blue-500/20 transition"
              >
                <Download className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">Export</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Slide-over Drawer */}
      <LocationSlideDrawer isOpen={isSlideOpen} onClose={() => setIsSlideOpen(false)} />
    </>
  );
};
