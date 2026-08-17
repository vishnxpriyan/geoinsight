import React, { useState } from 'react';
import { useApp } from '../context/AppContext';
import { MapView } from '../components/MapView';
import { StatusBadge } from '../components/StatusBadge';
import { Layers, MapPin } from 'lucide-react';

export const InteractiveMap: React.FC = () => {
  const {
    studyArea, osmStatus, gridSummary, accessibility, shadowSummary,
    recommendations, setSelectedGridId, setCurrentPage
  } = useApp();

  const [selectedCellInfo, setSelectedCellInfo] = useState<any | null>(null);

  const handleGridClick = (gridId: string, properties: any) => {
    setSelectedCellInfo(properties);
    setSelectedGridId(gridId);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-extrabold text-white flex items-center space-x-2">
            <Layers className="h-5 w-5 text-cyan-400" />
            <span>Interactive GIS Workspace</span>
          </h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Full-screen geospatial layer explorer with multi-layer overlays and cell inspector.
          </p>
        </div>

        {studyArea && (
          <div className="flex items-center space-x-2 text-xs font-mono bg-slate-900 px-3 py-1.5 rounded-xl border border-slate-800">
            <MapPin className="h-3.5 w-3.5 text-cyan-400" />
            <span className="text-slate-300 truncate max-w-[200px]">{studyArea.label}</span>
          </div>
        )}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
        <div className="lg:col-span-3">
          <MapView
            center={studyArea?.center}
            boundaryGeoJson={studyArea?.boundary_geojson}
            gridGeoJson={shadowSummary?.grid_geojson || accessibility?.grid_geojson || gridSummary?.grid_geojson}
            hospitalsGeoJson={osmStatus?.layers?.['Hospital']}
            schoolsGeoJson={osmStatus?.layers?.['School']}
            busStopsGeoJson={osmStatus?.layers?.['Bus Stop']}
            candidateSites={recommendations?.top_candidates || []}
            onGridClick={handleGridClick}
            height="620px"
          />
        </div>

        <div className="space-y-4">
          <div className="p-4 rounded-2xl bg-slate-900/70 border border-slate-800 space-y-3 backdrop-blur-sm">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center justify-between">
              <span>Grid Cell Inspector</span>
              {selectedCellInfo && (
                <span className="text-cyan-400 font-mono">{selectedCellInfo.grid_id}</span>
              )}
            </h3>

            {selectedCellInfo ? (
              <div className="space-y-3 text-xs">
                <div className="flex items-center justify-between p-2 rounded bg-slate-950">
                  <span className="text-slate-400">Classification:</span>
                  <StatusBadge status={selectedCellInfo.classification || 'Good'} />
                </div>

                <div className="flex items-center justify-between p-2 rounded bg-slate-950 font-mono">
                  <span className="text-slate-400 font-sans">Accessibility:</span>
                  <span className="text-cyan-300 font-bold">
                    {selectedCellInfo.accessibility_score ?? '--'}/100
                  </span>
                </div>

                <div className="p-2.5 rounded bg-slate-950 space-y-1.5 text-[11px]">
                  <div className="flex justify-between">
                    <span className="text-slate-400">🏥 Nearest Hospital:</span>
                    <span className="font-mono text-slate-200">
                      {selectedCellInfo.hospital_distance_m
                        ? `${(selectedCellInfo.hospital_distance_m / 1000).toFixed(2)} km`
                        : '--'}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">🏫 Nearest School:</span>
                    <span className="font-mono text-slate-200">
                      {selectedCellInfo.school_distance_m
                        ? `${(selectedCellInfo.school_distance_m / 1000).toFixed(2)} km`
                        : '--'}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-400">🚌 Nearest Transit:</span>
                    <span className="font-mono text-slate-200">
                      {selectedCellInfo.bus_stop_distance_m
                        ? `${(selectedCellInfo.bus_stop_distance_m / 1000).toFixed(2)} km`
                        : '--'}
                    </span>
                  </div>
                </div>

                {selectedCellInfo.classification_reason && (
                  <div className="p-2.5 rounded bg-slate-950/80 text-[11px] text-slate-300 italic border border-slate-800/80">
                    &ldquo;{selectedCellInfo.classification_reason}&rdquo;
                  </div>
                )}

                <button
                  onClick={() => setCurrentPage('explainability')}
                  className="w-full py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-bold text-xs shadow-sm transition"
                >
                  Full Diagnostic
                </button>
              </div>
            ) : (
              <div className="p-6 text-center text-slate-500 text-xs">
                Click any cell on the map to inspect its real network distances and deficit diagnosis.
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
