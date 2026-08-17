import React, { useEffect } from 'react';
import { MapContainer, TileLayer, GeoJSON, CircleMarker, Popup, useMap, LayersControl } from 'react-leaflet';
import { Legend } from './Legend';
import { StatusBadge } from './StatusBadge';
import { Sparkles, MapPin, Building, GraduationCap, Bus } from 'lucide-react';
import 'leaflet/dist/leaflet.css';

interface MapViewProps {
  center?: [number, number];
  zoom?: number;
  boundaryGeoJson?: any;
  gridGeoJson?: any;
  hospitalsGeoJson?: any;
  schoolsGeoJson?: any;
  busStopsGeoJson?: any;
  candidateSites?: any[];
  onGridClick?: (gridId: string, properties: any) => void;
  height?: string;
  showLegend?: boolean;
}

// Helper to auto-fit bounds
const AutoFitBounds: React.FC<{ geojson?: any; center?: [number, number] }> = ({ geojson, center }) => {
  const map = useMap();
  useEffect(() => {
    if (geojson && geojson.features && geojson.features.length > 0) {
      try {
        const L = (window as any).L;
        if (L) {
          const layer = L.geoJSON(geojson);
          const bounds = layer.getBounds();
          if (bounds.isValid()) {
            map.fitBounds(bounds, { padding: [30, 30] });
          }
        }
      } catch (e) {
        // Fallback to center
        if (center) map.setView(center, 12);
      }
    } else if (center) {
      map.setView(center, 12);
    }
  }, [geojson, center, map]);
  return null;
};

export const MapView: React.FC<MapViewProps> = ({
  center = [10.7905, 78.7047], // Default to Trichy
  zoom = 12,
  boundaryGeoJson,
  gridGeoJson,
  hospitalsGeoJson,
  schoolsGeoJson,
  busStopsGeoJson,
  candidateSites = [],
  onGridClick,
  height = '500px',
  showLegend = true,
}) => {
  // Grid cell styling based on classification or accessibility
  const styleGridCell = (feature: any) => {
    const classification = feature.properties?.classification;
    const score = feature.properties?.accessibility_score;

    let fillColor = '#3B82F6'; // Default blue
    let fillOpacity = 0.25;

    if (classification === 'Service Shadow') {
      fillColor = '#EF4444'; // Red
      fillOpacity = 0.55;
    } else if (classification === 'Moderate') {
      fillColor = '#F59E0B'; // Amber
      fillOpacity = 0.40;
    } else if (classification === 'Good') {
      fillColor = '#10B981'; // Green
      fillOpacity = 0.30;
    } else if (score !== undefined && score !== null) {
      // Color gradient by score
      if (score < 40) fillColor = '#EF4444';
      else if (score < 70) fillColor = '#F59E0B';
      else fillColor = '#10B981';
      fillOpacity = 0.40;
    }

    return {
      fillColor,
      weight: 1,
      opacity: 0.8,
      color: '#475569',
      fillOpacity,
    };
  };

  const onEachGridFeature = (feature: any, layer: any) => {
    const p = feature.properties || {};
    const gridId = p.grid_id || 'GRID';
    const score = p.accessibility_score !== undefined ? `${p.accessibility_score}/100` : 'N/A';
    const classification = p.classification || 'Unclassified';
    const pop = p.population !== undefined ? p.population.toLocaleString() : 'Unavailable';
    const reason = p.classification_reason || 'Standard metric threshold calculation.';

    const hDist = p.hospital_distance_m ? `${(p.hospital_distance_m / 1000).toFixed(1)} km` : 'N/A';
    const sDist = p.school_distance_m ? `${(p.school_distance_m / 1000).toFixed(1)} km` : 'N/A';
    const bDist = p.bus_stop_distance_m ? `${(p.bus_stop_distance_m / 1000).toFixed(1)} km` : 'N/A';

    layer.bindPopup(`
      <div style="font-family: inherit; min-width: 200px; color: #f8fafc;">
        <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #334155; padding-bottom: 6px; margin-bottom: 8px;">
          <strong style="font-size: 13px; color: #38bdf8;">${gridId}</strong>
          <span style="font-size: 11px; font-weight: 600; padding: 2px 6px; border-radius: 4px; background: ${
            classification === 'Service Shadow' ? '#7f1d1d; color: #fca5a5' :
            classification === 'Moderate' ? '#78350f; color: #fcd34d' : '#064e3b; color: #6ee7b7'
          };">${classification}</span>
        </div>
        <div style="font-size: 11px; line-height: 1.5; color: #cbd5e1;">
          <div><b>Accessibility Score:</b> <span style="color: #60a5fa; font-weight: bold;">${score}</span></div>
          <div><b>Population:</b> ${pop}</div>
          <div style="margin-top: 4px; padding-top: 4px; border-top: 1px solid #1e293b;">
            <div>🏥 Hospital: ${hDist}</div>
            <div>🏫 School: ${sDist}</div>
            <div>🚌 Transit: ${bDist}</div>
          </div>
          <div style="margin-top: 6px; font-size: 10px; color: #94a3b8; font-style: italic;">
            ${reason}
          </div>
        </div>
      </div>
    `);

    layer.on({
      click: () => {
        if (onGridClick) {
          onGridClick(gridId, p);
        }
      },
    });
  };

  return (
    <div className="relative w-full rounded-2xl overflow-hidden border border-slate-800 shadow-2xl bg-slate-950" style={{ height }}>
      <MapContainer
        center={center}
        zoom={zoom}
        scrollWheelZoom={true}
        className="w-full h-full"
      >
        <AutoFitBounds geojson={boundaryGeoJson || gridGeoJson} center={center} />

        <LayersControl position="topright">
          {/* Base Layers */}
          <LayersControl.BaseLayer checked name="Dark Matter (GIS)">
            <TileLayer
              attribution='&copy; <a href="https://carto.com/">CARTO</a>'
              url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
            />
          </LayersControl.BaseLayer>
          <LayersControl.BaseLayer name="OpenStreetMap Standard">
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
          </LayersControl.BaseLayer>

          {/* Study Boundary Layer */}
          {boundaryGeoJson && (
            <LayersControl.Overlay checked name="Study Boundary">
              <GeoJSON
                data={boundaryGeoJson}
                style={{
                  color: '#38BDF8',
                  weight: 2.5,
                  dashArray: '6, 6',
                  fillColor: '#0284C7',
                  fillOpacity: 0.05,
                }}
              />
            </LayersControl.Overlay>
          )}

          {/* Spatial Grid Cells Layer */}
          {gridGeoJson && (
            <LayersControl.Overlay checked name="Analysis Grid">
              <GeoJSON
                key={JSON.stringify(gridGeoJson).length}
                data={gridGeoJson}
                style={styleGridCell}
                onEachFeature={onEachGridFeature}
              />
            </LayersControl.Overlay>
          )}
        </LayersControl>

        {/* Hospital Markers */}
        {hospitalsGeoJson?.features?.map((f: any, i: number) => {
          const geom = f.geometry;
          const coords = geom.type === 'Point' ? geom.coordinates : [geom.coordinates[0][0][0], geom.coordinates[0][0][1]];
          const name = f.properties?.name || 'Hospital / Clinic';
          return (
            <CircleMarker
              key={`hosp-${i}`}
              center={[coords[1], coords[0]]}
              radius={5}
              pathOptions={{ fillColor: '#EF4444', color: '#FFFFFF', weight: 1.5, fillOpacity: 0.9 }}
            >
              <Popup>
                <div className="text-xs">
                  <div className="font-bold text-rose-400">🏥 {name}</div>
                  <div className="text-slate-400 text-[10px]">OpenStreetMap Facility</div>
                </div>
              </Popup>
            </CircleMarker>
          );
        })}

        {/* School Markers */}
        {schoolsGeoJson?.features?.map((f: any, i: number) => {
          const geom = f.geometry;
          const coords = geom.type === 'Point' ? geom.coordinates : [geom.coordinates[0][0][0], geom.coordinates[0][0][1]];
          const name = f.properties?.name || 'School / College';
          return (
            <CircleMarker
              key={`sch-${i}`}
              center={[coords[1], coords[0]]}
              radius={4.5}
              pathOptions={{ fillColor: '#3B82F6', color: '#FFFFFF', weight: 1.5, fillOpacity: 0.9 }}
            >
              <Popup>
                <div className="text-xs">
                  <div className="font-bold text-blue-400">🏫 {name}</div>
                  <div className="text-slate-400 text-[10px]">OpenStreetMap Facility</div>
                </div>
              </Popup>
            </CircleMarker>
          );
        })}

        {/* Bus Stop Markers */}
        {busStopsGeoJson?.features?.map((f: any, i: number) => {
          const geom = f.geometry;
          const coords = geom.type === 'Point' ? geom.coordinates : [geom.coordinates[0][0][0], geom.coordinates[0][0][1]];
          const name = f.properties?.name || 'Transit Stop';
          return (
            <CircleMarker
              key={`bus-${i}`}
              center={[coords[1], coords[0]]}
              radius={3.5}
              pathOptions={{ fillColor: '#F59E0B', color: '#FFFFFF', weight: 1, fillOpacity: 0.85 }}
            >
              <Popup>
                <div className="text-xs">
                  <div className="font-bold text-amber-400">🚌 {name}</div>
                  <div className="text-slate-400 text-[10px]">Public Transit Node</div>
                </div>
              </Popup>
            </CircleMarker>
          );
        })}

        {/* Candidate Site Markers */}
        {candidateSites.map((c, i) => (
          <CircleMarker
            key={`cand-${i}`}
            center={[c.latitude, c.longitude]}
            radius={8}
            pathOptions={{ fillColor: '#06B6D4', color: '#FFFFFF', weight: 2.5, fillOpacity: 0.95 }}
          >
            <Popup>
              <div className="text-xs space-y-1" style={{ minWidth: 180 }}>
                <div className="flex items-center justify-between border-b border-slate-700 pb-1">
                  <span className="font-bold text-cyan-400">{c.candidate_id || `SITE_${i+1}`}</span>
                  <span className="bg-cyan-950 text-cyan-300 font-mono text-[10px] px-1.5 py-0.5 rounded border border-cyan-800">
                    Score: {c.suitability_score?.toFixed(1)}/100
                  </span>
                </div>
                <div className="text-[11px] text-slate-300">
                  <div>Shadow Grids Served: <b>{c.shadow_grids_served}</b></div>
                  <div>Nearest Deficit: <b>{c.distance_to_shadow_m?.toFixed(0)} m</b></div>
                </div>
                <div className="text-[9px] text-slate-400 italic pt-1 border-t border-slate-800">
                  Potentially Suitable Candidate Site
                </div>
              </div>
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>

      {/* Floating Interactive Legend */}
      {showLegend && (
        <div className="absolute bottom-5 left-5 z-[1000]">
          <Legend />
        </div>
      )}
    </div>
  );
};
