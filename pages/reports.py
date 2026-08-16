"""
Reports & Downloads Page

Export analysis results in multiple formats.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import json

from utils.logging import get_logger

logger = get_logger(__name__)


def render():
    """Render reports and downloads interface."""
    
    st.title("📥 Reports & Downloads")
    st.markdown("""
    Export your analysis results in multiple formats for further processing,
    archiving, or sharing.
    """)
    
    # Check if analysis exists
    grid = st.session_state.get("grid")
    
    if grid is None:
        st.error("❌ No analysis results available")
        st.info("Complete an analysis workflow first to generate reports")
        return
    
    st.divider()
    
    # Project summary
    st.subheader("📊 Project Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Study Area", st.session_state.get("location_label", "Unknown"))
    
    with col2:
        st.metric("Grid Cells", len(grid))
    
    with col3:
        st.metric("Analysis Date", datetime.now().strftime("%Y-%m-%d %H:%M"))
    
    st.divider()
    
    # Export options
    st.subheader("📥 Export Results")
    
    # Tabs for different export types
    tab1, tab2, tab3, tab4 = st.tabs(
        ["Grid Analysis", "Facilities & Infrastructure", "Candidates", "Summary Report"]
    )
    
    # TAB 1: Grid Analysis
    with tab1:
        st.markdown("**Analysis Grid Export**")
        st.caption("All grid cells with accessibility and classification data")
        
        # Prepare data
        grid_export = grid.drop(columns=["geometry"], errors="ignore").copy()
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV
            csv_data = grid_export.to_csv(index=False)
            st.download_button(
                "📥 Download as CSV",
                csv_data,
                "geoinsight_grid_analysis.csv",
                "text/csv",
                use_container_width=True
            )
        
        with col2:
            # Excel
            try:
                import io
                buffer = io.BytesIO()
                grid_export.to_excel(buffer, index=False, sheet_name="Analysis Grid")
                buffer.seek(0)
                st.download_button(
                    "📥 Download as Excel",
                    buffer.getvalue(),
                    "geoinsight_grid_analysis.xlsx",
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
            except Exception as e:
                st.warning(f"Excel export not available: {e}")
        
        # GeoJSON
        st.markdown("**Spatial Formats**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            geojson_data = grid.to_json()
            st.download_button(
                "🗺️ Download as GeoJSON",
                geojson_data,
                "geoinsight_grid_analysis.geojson",
                "application/geo+json",
                use_container_width=True
            )
        
        with col2:
            # GeoPackage
            try:
                import tempfile
                import os
                
                with tempfile.TemporaryDirectory() as tmpdir:
                    gpkg_path = os.path.join(tmpdir, "geoinsight.gpkg")
                    grid.to_file(gpkg_path, driver="GPKG", layer="analysis_grid")
                    
                    with open(gpkg_path, "rb") as f:
                        gpkg_data = f.read()
                    
                    st.download_button(
                        "🗺️ Download as GeoPackage",
                        gpkg_data,
                        "geoinsight_grid_analysis.gpkg",
                        "application/octet-stream",
                        use_container_width=True
                    )
            except Exception as e:
                st.warning(f"GeoPackage export not available: {e}")
    
    # TAB 2: Facilities & Infrastructure
    with tab2:
        st.markdown("**OpenStreetMap Facilities Export**")
        
        osm_data = st.session_state.get("osm", {})
        
        if not osm_data:
            st.info("No OSM data loaded")
        else:
            for facility_type, facility_gdf in osm_data.items():
                if facility_type not in ["roads", "boundary", "buildings", "parks", "water"]:
                    if facility_gdf is not None and not facility_gdf.empty:
                        
                        st.markdown(f"**{facility_type}** ({len(facility_gdf)} records)")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # CSV
                            csv_data = facility_gdf.drop(
                                columns=["geometry"], errors="ignore"
                            ).to_csv(index=False)
                            st.download_button(
                                f"📥 {facility_type} as CSV",
                                csv_data,
                                f"geoinsight_{facility_type.lower()}.csv",
                                "text/csv",
                                key=f"csv_{facility_type}"
                            )
                        
                        with col2:
                            # GeoJSON
                            geojson_data = facility_gdf.to_json()
                            st.download_button(
                                f"🗺️ {facility_type} as GeoJSON",
                                geojson_data,
                                f"geoinsight_{facility_type.lower()}.geojson",
                                "application/geo+json",
                                key=f"geojson_{facility_type}"
                            )
    
    # TAB 3: Candidate Sites
    with tab3:
        candidates = st.session_state.get("candidates")
        
        if candidates is None or candidates.empty:
            st.info("No candidate sites generated yet")
        else:
            st.markdown(f"**Candidate Infrastructure Sites** ({len(candidates)} sites)")
            
            candidates_export = candidates.drop(columns=["geometry"], errors="ignore").copy()
            
            col1, col2 = st.columns(2)
            
            with col1:
                csv_data = candidates_export.to_csv(index=False)
                st.download_button(
                    "📥 Download as CSV",
                    csv_data,
                    "geoinsight_candidate_sites.csv",
                    "text/csv",
                    use_container_width=True
                )
            
            with col2:
                geojson_data = candidates.to_json()
                st.download_button(
                    "🗺️ Download as GeoJSON",
                    geojson_data,
                    "geoinsight_candidate_sites.geojson",
                    "application/geo+json",
                    use_container_width=True
                )
    
    # TAB 4: Summary Report
    with tab4:
        st.markdown("**Analysis Summary Report**")
        
        # Generate summary
        summary = generate_summary_report()
        
        # Download as text
        st.download_button(
            "📥 Download Summary Report (Text)",
            summary,
            "geoinsight_summary_report.txt",
            "text/plain",
            use_container_width=True
        )
        
        # Display summary
        st.markdown("**Report Preview:**")
        st.text(summary)
    
    st.divider()
    
    # Data sources
    st.subheader("📦 Data Sources Used")
    
    if st.session_state.get("sources"):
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
    
    # Disclaimer
    st.subheader("⚠️ Important Disclaimer")
    
    st.markdown("""
    **GeoInsight AI is a decision-support tool only.**
    
    Candidate locations represent *spatial suitability* recommendations based on
    GIS analysis of provided data. They do NOT constitute:
    - Legal ownership determinations
    - Zoning or land-use approval
    - Environmental clearance
    - Construction feasibility analysis
    - Government authorization
    
    Before implementation, verify all results through authoritative sources and
    statutory processes.
    
    **Data Limitations**:
    - OpenStreetMap data may be incomplete
    - User-supplied data accuracy is critical
    - Results reflect only analyzed factors
    - Thresholds and weights affect outcomes
    """)


def generate_summary_report():
    """Generate a text summary report of the analysis."""
    
    grid = st.session_state.get("grid")
    
    report = f"""
================================================================================
                        GeoInsight AI - Analysis Report
================================================================================

PROJECT INFORMATION
-------------------
Study Area:        {st.session_state.get("location_label", "Unknown")}
Analysis Date:     {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Grid Size:         {st.session_state.get("grid_size", "Unknown")} meters
Primary Service:   {st.session_state.get("service", "Unknown")}

ANALYSIS SUMMARY
---------------
Total Grid Cells:  {len(grid)}

"""
    
    if "classification" in grid.columns:
        classification_counts = grid["classification"].value_counts()
        report += "Service Shadow Classification:\n"
        for classification, count in classification_counts.items():
            pct = (count / len(grid)) * 100
            report += f"  {classification}: {count} cells ({pct:.1f}%)\n"
        report += "\n"
    
    if "population" in grid.columns:
        total_pop = grid["population"].sum()
        report += f"Population Analysis\n"
        report += f"  Total Population: {total_pop:,.0f}\n"
        
        if "classification" in grid.columns:
            shadow_pop = grid[grid["classification"] == "Service Shadow"]["population"].sum()
            shadow_pct = (shadow_pop / total_pop * 100) if total_pop > 0 else 0
            report += f"  In Service Shadow: {shadow_pop:,.0f} ({shadow_pct:.1f}%)\n"
        report += "\n"
    
    if "accessibility_score" in grid.columns:
        avg_score = grid["accessibility_score"].mean()
        report += f"Accessibility Metrics\n"
        report += f"  Average Score: {avg_score:.1f}/100\n"
        report += f"  Min Score: {grid['accessibility_score'].min():.1f}/100\n"
        report += f"  Max Score: {grid['accessibility_score'].max():.1f}/100\n"
        report += "\n"
    
    candidates = st.session_state.get("candidates")
    if candidates is not None and not candidates.empty:
        report += f"Infrastructure Recommendations\n"
        report += f"  Candidate Sites: {len(candidates)}\n"
        report += f"  Top Score: {candidates['suitability_score'].max():.1f}\n"
        report += f"  Avg Score: {candidates['suitability_score'].mean():.1f}\n"
        report += "\n"
    
    if st.session_state.get("ml_metrics"):
        metrics = st.session_state.get("ml_metrics")
        report += f"Machine Learning Model\n"
        report += f"  Model: {metrics.get('model_type', 'Unknown')}\n"
        report += f"  Accuracy: {metrics.get('accuracy', 0):.3f}\n"
        report += f"  F1 Score: {metrics.get('f1_score', 0):.3f}\n"
        report += "\n"
    
    report += f"""
DISCLAIMER
----------
This report is generated from spatial analysis of real data. Candidate sites
represent suitability recommendations only. All recommendations require
verification through authoritative government sources before implementation.

Legal ownership, zoning approval, environmental clearance, and construction
permissions must be verified independently.

================================================================================
                            End of Report
================================================================================
"""
    
    return report
