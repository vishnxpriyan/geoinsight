import folium
from streamlit_folium import st_folium

def render_map(state):
    boundary = state.get("boundary")
    if boundary is None: return None
    center = boundary.geometry.iloc[0].representative_point(); m = folium.Map([center.y, center.x], zoom_start=12, tiles="OpenStreetMap")
    folium.GeoJson(boundary, name="Study Area", style_function=lambda _: {"color":"#2563eb","fillOpacity":.06}).add_to(m)
    grid = state.get("grid")
    if grid is not None:
        def popup(f): return folium.Popup("<br>".join(f"<b>{k}</b>: {v}" for k,v in f["properties"].items() if k != "geometry"), max_width=350)
        folium.GeoJson(grid, name="Analysis Grid", popup=folium.GeoJsonPopup(fields=[c for c in grid.columns if c != "geometry"])).add_to(m)
    for name, color in [("Hospital","red"),("School","blue"),("Bus Stop","green")]:
        frame = state.get("osm",{}).get(name)
        if frame is not None and not frame.empty:
            fg = folium.FeatureGroup(name=name)
            for _, row in frame.to_crs(4326).iterrows():
                p = row.geometry.representative_point(); folium.CircleMarker([p.y,p.x], radius=4, color=color, fill=True).add_to(fg)
            fg.add_to(m)
    for key, name in [("land","Land / parcels"),("candidates","Potentially Suitable Candidate Sites")]:
        frame=state.get(key)
        if frame is not None and not frame.empty: folium.GeoJson(frame, name=name).add_to(m)
    folium.LayerControl().add_to(m); return st_folium(m, height=600, use_container_width=True)
