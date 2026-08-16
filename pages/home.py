"""
Home Page - GeoInsight AI Dashboard

Displays project overview and analysis status.
Shows actual data status, not demo/fake data.
"""

import streamlit as st
import datetime


def render():
    """Render the home dashboard."""
    
    # Header
    st.title("🗺️ GeoInsight AI")
    st.markdown("### AI-Powered Public Service Accessibility & Infrastructure Planning")
    
    # Project Description
    st.markdown("""
    **GeoInsight AI** is a decision-support system for identifying underserved geographic areas
    and recommending infrastructure development sites based on actual spatial data analysis.
    
    Using real OpenStreetMap data, population records, and road networks, the system:
    - Analyzes accessibility to essential public services
    - Detects service shadow areas (underserved communities)
    - Generates evidence-based infrastructure recommendations
    - Provides transparent, explainable analysis
    """)
    
    st.divider()
    
    # Analysis Workflow
    st.subheader("📊 Analysis Workflow")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Phase 1: Data Collection**
        1. Select study area
        2. Retrieve OSM data
        3. Upload population data
        """)
    
    with col2:
        st.markdown("""
        **Phase 2: Analysis**
        4. Create analysis grid
        5. Calculate accessibility
        6. Detect service shadows
        """)
    
    with col3:
        st.markdown("""
        **Phase 3: Recommendations**
        7. Analyze land suitability
        8. Generate candidate sites
        9. Explain results
        """)
    
    st.divider()
    
    # Current Analysis Status
    st.subheader("📍 Current Analysis Status")
    
    # Create status columns
    status_col1, status_col2, status_col3 = st.columns(3)
    
    with status_col1:
        boundary = st.session_state.get("boundary")
        if boundary is not None:
            st.success("✅ Study Area Selected")
            st.caption(st.session_state.get("location_label", "Location set"))
        else:
            st.info("⏳ No study area selected")
    
    with status_col2:
        grid = st.session_state.get("grid")
        if grid is not None:
            st.success(f"✅ Grid Created ({len(grid)} cells)")
        else:
            st.info("⏳ Grid not generated")
    
    with status_col3:
        if "classification" in st.session_state.get("grid", {}):
            st.success("✅ Service Shadow Analysis Complete")
        else:
            st.info("⏳ Shadow analysis pending")
    
    st.divider()
    
    # Key Metrics (only if analysis has been performed)
    grid = st.session_state.get("grid")
    if grid is not None and len(grid) > 0:
        st.subheader("📈 Analysis Summary")
        
        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
        
        with metric_col1:
            st.metric("Grid Cells", len(grid))
        
        with metric_col2:
            if "population" in grid.columns:
                total_pop = grid["population"].sum()
                st.metric("Total Population", f"{total_pop:,.0f}")
            else:
                st.metric("Population Data", "Not loaded")
        
        with metric_col3:
            if "accessibility_score" in grid.columns:
                avg_access = grid["accessibility_score"].mean()
                st.metric("Avg Accessibility Score", f"{avg_access:.1f}/100")
            else:
                st.metric("Accessibility", "Pending")
        
        with metric_col4:
            if "classification" in grid.columns:
                shadow_count = (grid["classification"] == "Service Shadow").sum()
                st.metric("Service Shadow Grids", shadow_count)
            else:
                st.metric("Shadow Detection", "Pending")
        
        st.divider()
    
    # Data Sources
    if st.session_state.get("sources"):
        st.subheader("📦 Data Sources")
        
        import pandas as pd
        sources_df = pd.DataFrame([
            {
                "Dataset": k,
                "Source": v.get("source", "Unknown"),
                "Records": v.get("records", "?"),
                "Retrieved": v.get("timestamp", "")
            }
            for k, v in st.session_state.get("sources", {}).items()
        ])
        
        st.dataframe(sources_df, use_container_width=True, hide_index=True)
        
        st.divider()
    
    # Call to Action
    st.subheader("🚀 Get Started")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📍 Select Study Area", use_container_width=True, type="primary"):
            st.session_state["page"] = "Location Selection"
            st.rerun()
    
    with col2:
        if grid is not None:
            if st.button("🎯 View Analysis", use_container_width=True):
                st.session_state["page"] = "Interactive Map"
                st.rerun()
    
    with col3:
        if st.session_state.get("candidates") is not None:
            if st.button("📊 View Results", use_container_width=True):
                st.session_state["page"] = "Infrastructure Recommendation"
                st.rerun()
    
    st.divider()
    
    # Important Notes
    st.subheader("⚠️ Important Notes")
    
    st.markdown("""
    - **Real Data Only**: This system uses actual OpenStreetMap data and user-supplied datasets.
      No simulated or demo data is used.
    
    - **Decision Support**: Candidate locations are suitability recommendations based on spatial
      analysis. Legal ownership, zoning, and environmental clearance must be verified through
      authoritative government sources before implementation.
    
    - **Data Quality**: Results depend on the quality and completeness of available data. Some
      services may not be fully mapped in OpenStreetMap.
    
    - **Transparency**: All calculations use documented, rule-based or machine-learning methods
      that can be explained and verified.
    """)
