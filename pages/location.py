"""
Location Selection Page

Allow users to select a real study area by place name or coordinates.
Validates location against OpenStreetMap/Nominatim.
"""

import streamlit as st
from services.osm_service import geocode_boundary, boundary_from_point
from components.map import render_map
from utils.errors import handle_error, show_success


def render():
    """Render location selection interface."""
    
    st.title("📍 Location Selection")
    st.markdown("""
    Select a real geographic area for infrastructure analysis.
    The system will retrieve current OpenStreetMap data for your study area.
    """)
    
    # Selection method
    mode = st.radio(
        "How would you like to select your study area?",
        ["Place Name Search", "Latitude & Longitude"],
        horizontal=True
    )
    
    if mode == "Place Name Search":
        render_place_search()
    else:
        render_coordinate_selection()
    
    # Display current selection
    if st.session_state.get("boundary") is not None:
        st.divider()
        st.subheader("📍 Current Study Area")
        render_map(st.session_state)
        
        st.success(f"✅ Study area selected: **{st.session_state.get('location_label', 'Unknown')}**")


def render_place_search():
    """Render place name search interface."""
    
    st.subheader("Enter Location Details")
    st.caption("You can enter as little or as much detail as needed. Example: 'Trichy, Tamil Nadu, India'")
    
    # Create columns for input fields
    col1, col2 = st.columns(2)
    
    with col1:
        country = st.text_input(
            "Country",
            placeholder="e.g., India",
            help="Country name"
        )
    
    with col2:
        state = st.text_input(
            "State / Province",
            placeholder="e.g., Tamil Nadu",
            help="State or province name"
        )
    
    col1, col2 = st.columns(2)
    
    with col1:
        district = st.text_input(
            "District",
            placeholder="e.g., Tiruchirappalli",
            help="District name"
        )
    
    with col2:
        city = st.text_input(
            "City / Town",
            placeholder="e.g., Trichy",
            help="City or town name"
        )
    
    area = st.text_input(
        "Area / Locality (Optional)",
        placeholder="e.g., Cantonment",
        help="Specific area or locality"
    )
    
    # Build query
    query = ", ".join(x for x in [area, city, district, state, country] if x.strip())
    
    if st.button("✓ Validate & Select Study Area", type="primary", use_container_width=True):
        if not query:
            st.error("❌ Please enter at least one location field")
            return
        
        st.info(f"🔍 Searching for: **{query}**...")
        
        try:
            st.session_state.boundary = geocode_boundary(query)
            st.session_state.location_label = query
            show_success(f"Study area selected: {query}")
            st.rerun()
            
        except Exception as e:
            handle_error(e, context="Location Selection")


def render_coordinate_selection():
    """Render coordinate-based selection interface."""
    
    st.subheader("Enter Coordinates")
    st.caption("Define a circular study area around a point location")
    
    col1, col2 = st.columns(2)
    
    with col1:
        lat = st.number_input(
            "Latitude (degrees)",
            min_value=-90.0,
            max_value=90.0,
            value=0.0,
            step=0.001,
            format="%.6f",
            help="Latitude in decimal degrees (-90 to 90)"
        )
    
    with col2:
        lon = st.number_input(
            "Longitude (degrees)",
            min_value=-180.0,
            max_value=180.0,
            value=0.0,
            step=0.001,
            format="%.6f",
            help="Longitude in decimal degrees (-180 to 180)"
        )
    
    # Study area radius options
    radius_options = {
        "1 km": 1000,
        "2 km": 2000,
        "5 km": 5000,
        "10 km": 10000,
        "15 km": 15000,
        "20 km": 20000
    }
    
    radius_km = st.select_slider(
        "Study Area Radius",
        options=list(radius_options.keys()),
        value="5 km",
        help="Radius of circular study area"
    )
    
    radius_m = radius_options[radius_km]
    
    # Custom radius option
    use_custom = st.checkbox("Use custom radius (metres)")
    if use_custom:
        radius_m = st.number_input(
            "Custom Radius (metres)",
            min_value=100,
            max_value=50000,
            value=radius_m,
            step=100,
            help="Enter radius in metres"
        )
    
    if st.button("✓ Create Study Area from Coordinates", type="primary", use_container_width=True):
        try:
            st.session_state.boundary = boundary_from_point(lat, lon, radius_m)
            st.session_state.location_label = (
                f"Coordinates ({lat:.4f}°N, {lon:.4f}°E) - {radius_m}m radius"
            )
            show_success(f"Study area created at ({lat:.4f}, {lon:.4f}) with {radius_m}m radius")
            st.rerun()
            
        except Exception as e:
            handle_error(e, context="Coordinate-based Selection")
