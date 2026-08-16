"""
Infrastructure Recommendation Page

Generate potentially suitable candidate sites for infrastructure development.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

from services.recommendation_service import generate_candidates
from utils.errors import handle_error, show_info, show_warning, show_success
from utils.logging import get_logger

logger = get_logger(__name__)


def render():
    """Render recommendations interface."""
    
    st.title("🏗️ Infrastructure Recommendations")
    st.markdown("""
    Generate potentially suitable candidate sites for infrastructure development
    based on service shadow analysis and land suitability.
    
    **Important**: Candidate locations are suitability recommendations based on
    spatial analysis. Actual development requires verification of:
    - Legal ownership and land title
    - Zoning and planning approval
    - Environmental clearance
    - Construction permissions
    """)
    
    # Check prerequisites
    missing_requirements = []
    
    if st.session_state.get("grid") is None:
        missing_requirements.append("Accessibility analysis")
    
    if "classification" not in st.session_state.get("grid", {}):
        missing_requirements.append("Service shadow classification")
    
    if st.session_state.get("land") is None:
        missing_requirements.append("Land/parcel data")
    
    if missing_requirements:
        st.error(f"❌ Missing: {', '.join(missing_requirements)}")
        st.info("Required workflow:")
        st.markdown("""
        1. **Accessibility Analysis** → Analyze accessibility to services
        2. **Service Shadow Analysis** → Identify underserved areas  
        3. **Data Sources** → Upload land/parcel/zoning geometries
        4. **Recommendations** → Generate candidate sites
        """)
        return
    
    st.divider()
    
    # Configuration
    st.subheader("⚙️ Candidate Site Generation")
    
    min_distance = st.number_input(
        "Minimum Distance from Existing Facilities (m)",
        min_value=100,
        max_value=10000,
        value=500,
        step=100,
        help="Candidate sites must be this distance from existing facilities to avoid duplication"
    )
    
    st.divider()
    
    # Generate candidates
    if st.button("🔍 Generate Potentially Suitable Candidate Sites", type="primary", use_container_width=True):
        try:
            st.info("🔄 Analyzing land suitability and generating candidates...")
            logger.info(f"Generating candidates with min_distance={min_distance}m")
            
            candidates = generate_candidates(
                st.session_state.get("grid"),
                st.session_state.get("land"),
                st.session_state.get("osm", {}).get("roads"),
                st.session_state.get("osm", {}),
                min_facility_distance_m=min_distance
            )
            
            st.session_state.candidates = candidates
            
            if len(candidates) == 0:
                show_warning("No suitable candidate sites found matching current criteria")
            else:
                show_success(f"✅ Generated {len(candidates)} candidate sites")
            
            logger.info(f"Candidate generation successful: {len(candidates)} sites")
            
        except Exception as e:
            handle_error(e, context="Candidate Site Generation")
            return
    
    st.divider()
    
    # Display results
    st.subheader("📊 Candidate Sites")
    
    candidates = st.session_state.get("candidates")
    
    if candidates is None or len(candidates) == 0:
        st.info("⏳ Generate candidate sites to view recommendations")
        return
    
    st.success(f"✅ {len(candidates)} candidate sites identified")
    
    # Summary metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Candidates", len(candidates))
    
    with col2:
        avg_score = candidates["suitability_score"].mean()
        st.metric("Avg Suitability Score", f"{avg_score:.1f}")
    
    with col3:
        max_score = candidates["suitability_score"].max()
        st.metric("Best Score", f"{max_score:.1f}")
    
    st.divider()
    
    # Suitability score distribution
    st.subheader("Score Distribution")
    
    fig_hist = px.histogram(
        candidates,
        x="suitability_score",
        title="Distribution of Candidate Suitability Scores",
        nbins=20,
        labels={"suitability_score": "Suitability Score"}
    )
    st.plotly_chart(fig_hist, use_container_width=True)
    
    st.divider()
    
    # Ranked candidates
    st.subheader("🏆 Top Candidate Sites")
    
    # Filter and sort
    n_show = st.slider("Show top N candidates", 1, len(candidates), min(10, len(candidates)))
    
    top_candidates = candidates.nlargest(n_show, "suitability_score").copy()
    
    # Display options
    display_cols = ["site_id", "suitability_score", "distance_to_shadow_m"]
    
    if "distance_to_existing_facility_m" in top_candidates.columns:
        display_cols.append("distance_to_existing_facility_m")
    
    # Show details as expandable cards
    for idx, (_, row) in enumerate(top_candidates.iterrows(), 1):
        with st.expander(
            f"🏆 Rank {idx}: {row['site_id']} - Score: {row['suitability_score']:.1f}",
            expanded=(idx == 1)
        ):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Site ID", row["site_id"])
                st.metric("Suitability Score", f"{row['suitability_score']:.1f}")
            
            with col2:
                st.metric("Distance to Shadow (m)", f"{row['distance_to_shadow_m']:.0f}")
                if "distance_to_existing_facility_m" in row:
                    dist_facility = row["distance_to_existing_facility_m"]
                    st.metric("Distance to Facility (m)", f"{dist_facility:.0f}")
            
            with col3:
                area = row.geometry.area if hasattr(row.geometry, 'area') else 0
                st.metric("Parcel Area (m²)", f"{area:,.0f}")
            
            st.markdown("**Recommendation**:")
            st.markdown(
                f"This site scores {row['suitability_score']:.1f}/100 for infrastructure "
                f"suitability based on proximity to service shadow areas and availability of land. "
                f"**Before proceeding:** Verify legal ownership, zoning compliance, environmental "
                f"impact, and construction permissions through authoritative local government records."
            )
    
    st.divider()
    
    # Detailed table
    st.subheader("📋 All Candidates (Detailed)")
    
    table_cols = ["site_id", "suitability_score", "distance_to_shadow_m", "distance_to_existing_facility_m"]
    available_cols = [c for c in table_cols if c in candidates.columns]
    
    st.dataframe(
        candidates[available_cols].sort_values("suitability_score", ascending=False),
        use_container_width=True,
        height=400
    )
    
    st.divider()
    
    # Export options
    st.subheader("📥 Export Results")
    
    col1, col2 = st.columns(2)
    
    with col1:
        csv_data = candidates.drop(columns=["geometry"], errors="ignore").to_csv(index=False)
        st.download_button(
            "📥 Download Candidates CSV",
            csv_data,
            "candidate_sites.csv",
            "text/csv",
            use_container_width=True
        )
    
    with col2:
        geojson_data = candidates.to_json()
        st.download_button(
            "📥 Download Candidates GeoJSON",
            geojson_data,
            "candidate_sites.geojson",
            "application/geo+json",
            use_container_width=True
        )
    
    st.divider()
    
    # Disclaimer
    st.subheader("⚠️ Important Disclaimer")
    st.markdown("""
    **Suitability ≠ Availability**
    
    Candidate locations represent *spatial suitability* for infrastructure based on:
    - Distance to service shadow areas
    - Distance from existing facilities
    - Land parcel availability from supplied data
    
    **These recommendations do NOT imply**:
    - Legal ownership or availability of land
    - Zoning permission for the proposed use
    - Environmental clearance
    - Construction feasibility
    - Government authorization
    
    **Before implementation**, verify:
    1. **Land Title**: Check official land registry for ownership
    2. **Zoning**: Verify permitted land use with local planning authority
    3. **Environmental**: Complete environmental impact assessment
    4. **Approvals**: Obtain necessary government permissions
    5. **Community**: Conduct stakeholder consultation
    """)
