# GeoInsight AI

Streamlit GIS and AI decision-support application that starts with zero data and only presents results calculated from current OpenStreetMap responses and user-uploaded datasets.

## Windows setup

```powershell
cd "C:\Users\Vishnu priyan\Documents\ChatGPT\geoinsight"
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation for this session, run `Set-ExecutionPolicy -Scope Process Bypass` first.

## Workflow

1. Set a boundary with a place name or coordinates.
2. Run Accessibility Analysis to retrieve live OSM facilities, road network, and create the selected grid size.
3. Upload and map real population data; upload land/parcels for candidate-site analysis.
4. Validate data, calculate service shadows, and export CSV/GeoJSON.
5. Upload a genuine labelled CSV only if ML training/evaluation is needed.

## Dataset rules

Population CSV requires explicit latitude, longitude, and numeric population column mapping. For area-weighted population allocation, provide a GeoJSON/GeoPackage/Shapefile polygon dataset with a numeric population field. Land and parcel inputs require geographic vector geometry. Legal availability is never inferred.

## OSM responsibility

The app caches analysis in the Streamlit session and only requests OSM when the user runs/refreshes analysis. Use reasonably sized study areas and respect OpenStreetMap/Overpass service capacity.
