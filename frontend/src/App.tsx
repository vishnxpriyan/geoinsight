import React from 'react';
import { useApp } from './context/AppContext';
import { Navbar } from './components/Navbar';
import { Sidebar } from './components/Sidebar';

// Pages
import { LandingPage } from './pages/LandingPage';
import { Dashboard } from './pages/Dashboard';
import { LocationSelection } from './pages/LocationSelection';
import { DataSources } from './pages/DataSources';
import { DataValidation } from './pages/DataValidation';
import { AccessibilityAnalysis } from './pages/AccessibilityAnalysis';
import { ServiceShadow } from './pages/ServiceShadow';
import { PopulationAnalysis } from './pages/PopulationAnalysis';
import { MLAnalysis } from './pages/MLAnalysis';
import { ExplainableAI } from './pages/ExplainableAI';
import { Recommendations } from './pages/Recommendations';
import { InteractiveMap } from './pages/InteractiveMap';
import { ScenarioAnalysis } from './pages/ScenarioAnalysis';
import { Reports } from './pages/Reports';
import { About } from './pages/About';

export const App: React.FC = () => {
  const { currentPage } = useApp();

  const renderPage = () => {
    switch (currentPage) {
      case 'landing':
        return <LandingPage />;
      case 'dashboard':
        return <Dashboard />;
      case 'location':
      case 'location_grid':
        return <LocationSelection />;
      case 'data_sources':
        return <DataSources />;
      case 'data_validation':
        return <DataValidation />;
      case 'accessibility':
        return <AccessibilityAnalysis />;
      case 'shadows':
        return <ServiceShadow />;
      case 'population':
        return <PopulationAnalysis />;
      case 'ml':
        return <MLAnalysis />;
      case 'explainability':
        return <ExplainableAI />;
      case 'recommendations':
        return <Recommendations />;
      case 'interactive_map':
        return <InteractiveMap />;
      case 'scenario':
        return <ScenarioAnalysis />;
      case 'reports':
        return <Reports />;
      case 'about':
        return <About />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col selection:bg-blue-600 selection:text-white">
      {/* Top Navbar */}
      <Navbar />

      {/* Main Content Area */}
      <div className="flex-1 flex">
        {currentPage !== 'landing' && <Sidebar />}

        <main className={`flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full ${currentPage === 'landing' ? 'max-w-7xl' : ''}`}>
          {renderPage()}
        </main>
      </div>

      {/* Professional Footer */}
      <footer className="bg-slate-950 border-t border-slate-850 py-6 px-4 sm:px-6 lg:px-8 text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center space-x-2">
            <img src="/logo.svg" alt="GeoInsight AI" className="h-5 w-5 opacity-70" />
            <span className="font-semibold text-slate-300">GeoInsight AI</span>
            <span>&bull;</span>
            <span>Public Service Accessibility &amp; Infrastructure Planning System</span>
          </div>

          <div className="text-center md:text-right text-[11px] text-slate-500">
            Data Sources: OpenStreetMap &amp; User Datasets | Decision-Support System
          </div>
        </div>
      </footer>
    </div>
  );
};

export default App;
