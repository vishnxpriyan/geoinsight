"""
Interactive Map Page

Display all analysis layers on an interactive map with toggleable controls.
"""

import streamlit as st
from components.map import render_map


def render():
    """Render interactive map interface."""
    
    st.title("🗺️ Interactive Map")
    st.markdown("""
    Explore your analysis results on an interactive map.
    Use layer controls to show/hide different datasets.
    """)
    
    # Check if boundary exists
    if st.session_state.get("boundary") is None:
        st.error("❌ Please select a study area first")
        if st.button("Go to Location Selection"):
            st.session_state["page"] = "Location Selection"
            st.rerun()
        return
    
    st.divider()
    
    # Display map
    st.subheader("📍 Analysis Map")
    
    st.caption(
        f"Study Area: **{st.session_state.get('location_label', 'Unknown')}**"
    )
    
    # Render the map
    render_map(st.session_state)
    
    st.divider()
    
    # Map legend
    st.subheader("🎨 Legend")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Analysis Grid**
        - Color based on classification
        
        **Facilities** (Circles)
        - 🔴 Red: Hospitals
        - 🔵 Blue: Schools
        - 🟢 Green: Bus Stops
        """)
    
    with col2:
        st.markdown("""
        **Service Shadow Classification**
        - 🟢 Green: Good Access
        - 🟡 Yellow: Moderate Access
        - 🔴 Red: Service Shadow
        """)
    
    with col3:
        st.markdown("""
        **Other Layers**
        - Study Area: Boundary
        - Land/Parcels: From data
        - Candidates: ⭐ Stars
        """)
    
    st.divider()
    
    # Data status
    st.subheader("📊 Layers Available")
    
    available_layers = []
    
    if st.session_state.get("boundary") is not None:
        available_layers.append("✅ Study Area")
    
    if st.session_state.get("grid") is not None:
        grid_count = len(st.session_state.get("grid", []))
        available_layers.append(f"✅ Analysis Grid ({grid_count} cells)")
    
    osm_data = st.session_state.get("osm", {})
    for service in ["Hospital", "School", "Bus Stop"]:
        if service in osm_data and not osm_data[service].empty:
            count = len(osm_data[service])
            available_layers.append(f"✅ {service} ({count})")
    
    if st.session_state.get("land") is not None:
        available_layers.append(f"✅ Land/Parcels")
    
    if st.session_state.get("candidates") is not None:
        count = len(st.session_state.get("candidates", []))
        available_layers.append(f"✅ Candidate Sites ({count})")
    
    if available_layers:
        for layer in available_layers:
            st.caption(layer)
    else:
        st.info("No layers available. Complete analysis steps to generate map content.")
