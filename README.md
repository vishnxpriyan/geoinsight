# GeoInsight AI — AI-Powered Public Service Accessibility & Infrastructure Planning System

**GeoInsight AI** is a real-data geospatial intelligence (GIS) and AI decision-support platform designed to analyze public service accessibility (hospitals, schools, and public transport), identify underserved communities (**Service Shadows**), and evaluate **Potentially Suitable Candidate Sites** for evidence-based infrastructure planning.

---

## 🌟 Core System Highlights

- **Authentic Real Data Only**: Queries live OpenStreetMap (Overpass API / OSMnx) and user-uploaded datasets. No synthetic or hardcoded coordinates.
- **Metric Road Network Routing**: Evaluates shortest-path travel distances using NetworkX Dijkstra algorithms over OSM drivable topology.
- **Dynamic Projected Coordinate Systems (CRS)**: Transforms standard WGS84 coordinates (EPSG:4326) into accurate metric UTM projections for precise area and distance calculations.
- **Rule-Based & ML Explainability**: Clearly distinguishes deterministic GIS accessibility thresholds from trained Machine Learning feature contributions.
- **What-If Scenario Simulation**: Empirically simulates hypothetical facility construction to measure accessibility gains and shadow reduction before capital expenditure.
- **Decision-Support Classification**: Formally identifies candidate infrastructure locations as *"Potentially Suitable Candidate Sites"* without asserting legal title ownership.

---

## 🏗️ Architecture

```
GeoInsight AI Full-Stack Architecture
┌────────────────────────────────────────────────────────────────────────┐
│                          React + Vite Frontend                         │
│  - 15 Views (Landing, Dashboard, Sliding Location Selector, OSM,       │
│    Validation, Accessibility, Shadows, Population, ML, XAI, Sites,     │
│    Interactive Map Workspace, What-If Simulation, Reports, About)      │
│  - Leaflet / React-Leaflet GIS Multi-Layer Map Engine                  │
│  - Recharts for Empirical Distributions & Confusion Matrices           │
│  - Tailwind CSS Geospatial Dark/Light UI Design Tokens                 │
└───────────────────────────────────▲────────────────────────────────────┘
                                    │ REST JSON / GeoJSON / Binary Files
┌───────────────────────────────────▼────────────────────────────────────┐
│                            FastAPI Backend                             │
│  - Modular Routers (/api/location, /api/osm, /api/grid, etc.)          │
│  - Core GIS Services (OSMnx, GeoPandas, PyProj, NetworkX, Shapely)     │
│  - Scikit-Learn ML Training & Feature Importance Pipeline              │
│  - What-If Scenario Simulation Engine                                  │
│  - ReportLab PDF / GeoJSON / CSV Export Engine                         │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
- **Python**: Python 3.12 (Virtual Environment configured)
- **Node.js**: Node.js v18+ and npm

---

### 2. Running the FastAPI Backend

Open a terminal in the root project folder:

```powershell
# Activate virtual environment
.venv\Scripts\activate

# Navigate to backend directory
cd backend

# Start FastAPI server with live reload
python -m uvicorn app.main:app --reload --port 8000
```

- **Backend API URL**: `http://127.0.0.1:8000`
- **Interactive Swagger Documentation**: `http://127.0.0.1:8000/docs`
- **Health Check**: `http://127.0.0.1:8000/api/health`

---

### 3. Running the React Frontend

Open a second terminal:

```powershell
# Navigate to frontend directory
cd frontend

# Start Vite Development Server
npm run dev
```

- **Frontend Web Application URL**: `http://localhost:5173`

---

## 📊 Complete Analysis Workflow

1. **Study Area Selection**: Search city name (e.g. *Trichy, Tamil Nadu*) or use the interactive **Slide Location Selector** with radius sliders.
2. **Live OSM Ingestion**: Fetch real hospitals, schools, transit stops, and the drivable road network with automated local caching.
3. **Data Quality Validation**: Verify geometry validity, CRS, coordinate ranges, and missing values.
4. **Spatial Grid Tessellation**: Divide the study area into uniform 1km (or custom) metric cells.
5. **Accessibility Scoring**: Calculate network distances and weighted composite accessibility indices (0-100).
6. **Population Allocation**: Aggregate census points or area-weighted polygon overlays.
7. **Service Shadow Detection**: Detect underserved red zones with natural-language explainability.
8. **Candidate Site Recommendations**: Rank top candidate sites based on deficit proximity and facility separation gaps.
9. **What-If Scenario Simulation**: Simulate adding a hypothetical hospital or school to evaluate before vs. after metrics.
10. **Executive PDF & GIS Export**: Download full ReportLab PDF briefs, GeoJSON spatial files, and CSV datasets.

---

## ⚠️ Statutory Disclaimer

GeoInsight AI provides analytical decision support. Recommendations represent mathematical and geometric spatial suitability. They do **NOT** constitute legal land ownership verification, statutory zoning clearance, environmental clearance, or construction authorization. Physical validation against official municipal land records is required.
