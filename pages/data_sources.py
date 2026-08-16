import streamlit as st
import pandas as pd
import geopandas as gpd
from services.population_service import read_uploaded, csv_to_points
from utils.helpers import now_utc
def _upload(kind, key, needs_population=False):
    upload=st.file_uploader(f"Upload {kind} (CSV, GeoJSON, GeoPackage, Shapefile ZIP)", type=["csv","geojson","gpkg","zip"], key=f"upload_{key}")
    if not upload: return
    try:
        frame=read_uploaded(upload)
        if needs_population and not isinstance(frame,gpd.GeoDataFrame):
            st.dataframe(frame.head()); cols=list(frame.columns); a,b,c=st.columns(3); lat=a.selectbox("Latitude column",cols,key="lat"); lon=b.selectbox("Longitude column",cols,key="lon"); val=c.selectbox("Population column",cols,key="pop")
            if st.button("Map population columns"): frame=csv_to_points(frame,lat,lon,val); st.session_state[key]=frame; st.session_state[f"{key}_value"]=val; st.session_state.sources[key]={"source":"User uploaded dataset","timestamp":now_utc(),"records":len(frame)}; st.success("Population dataset mapped.")
        else:
            if not isinstance(frame,gpd.GeoDataFrame): raise ValueError("CSV land/parcels need coordinate mapping; use GeoJSON, GeoPackage, or Shapefile.")
            st.session_state[key]=frame.to_crs(4326) if frame.crs else frame; st.session_state.sources[key]={"source":"User uploaded dataset","timestamp":now_utc(),"records":len(frame)}; st.success(f"{kind} loaded.")
    except Exception as e: st.error(f"Could not read dataset: {e}")
def render():
    st.title("Data Sources")
    st.write("Only actual uploaded data is used. CSV population data requires explicit field mapping.")
    _upload("population data","population",True); _upload("land-use / zoning data","land"); _upload("parcel / government-land data","parcels")
    st.divider(); st.subheader("Current sources")
    st.dataframe(pd.DataFrame([{"dataset":k,**v} for k,v in st.session_state.sources.items()]) if st.session_state.sources else pd.DataFrame())
