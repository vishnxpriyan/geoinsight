"""
Service Shadow Analysis Page

Classifies grid cells as underserved areas based on accessibility metrics.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from services.shadow_service import detect_service_shadows
from utils.errors import handle_error, show_info, show_success
from utils.logging import get_logger

logger = get_logger(__name__)


def render():
    """Render service shadow analysis interface."""
    
    st.title("🌑 Service Shadow Analysis")
    st.markdown("""
    Classify grid cells based on accessibility metrics to identify underserved areas
    where public services are scarce or far away.
    """)
    
    # Check prerequisites
    if st.session_state.get("grid") is None:
        st.error("❌ Please run accessibility analysis first")
        if st.button("Go to Accessibility Analysis"):
            st.session_state["page"] = "Accessibility Analysis"
            st.rerun()
        return
    
    st.divider()
    
    # Configuration
    st.subheader("⚙️ Classification Settings")
    
    col1, col2 = st.columns(2)
    
    with col1:
        threshold_km = st.number_input(
            "Maximum Acceptable Distance (km)",
            min_value=0.5,
            max_value=50.0,
            value=5.0,
            step=0.5,
            help="Grids beyond this distance are classified as service shadow"
        )
        threshold_m = threshold_km * 1000
    
    with col2:
        use_population = st.checkbox(
            "Require Minimum Population",
            value=False,
            help="Only classify as shadow if population exceeds threshold"
        )
    
    population_threshold = None
    if use_population:
        if "population" not in st.session_state.get("grid", {}):
            st.warning("Population data not available - cannot apply population filter")
        else:
            population_threshold = st.number_input(
                "Minimum Population for Service Shadow",
                min_value=0,
                max_value=1000000,
                value=5000,
                step=1000,
                help="Minimum population for an area to be classified as shadow"
            )
    
    st.divider()
    
    # Run analysis
    st.subheader("🚀 Analysis")
    
    if st.button("🔍 Classify Service Shadow Areas", type="primary", use_container_width=True):
        try:
            st.info(f"Classifying grids with threshold {threshold_m/1000}km...")
            logger.info(f"Service shadow detection: threshold={threshold_m}m, pop_threshold={population_threshold}")
            
            grid = detect_service_shadows(
                st.session_state.get("grid"),
                st.session_state.get("service", "All Services"),
                threshold_m,
                population_threshold
            )
            
            st.session_state.grid = grid
            show_success("Service shadow classification completed")
            logger.info("Service shadow classification successful")
            
        except Exception as e:
            handle_error(e, context="Service Shadow Detection")
            return
    
    st.divider()
    
    # Display results
    st.subheader("📊 Results")
    
    grid = st.session_state.get("grid")
    
    if grid is None or "classification" not in grid.columns:
        st.info("⏳ Run analysis to classify service shadow areas")
        return
    
    # Summary statistics
    summary = grid["classification"].value_counts()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        good_count = len(grid[grid["classification"] == "Good"])
        st.metric("Good Access", good_count)
    
    with col2:
        moderate_count = len(grid[grid["classification"] == "Moderate"])
        st.metric("Moderate Access", moderate_count)
    
    with col3:
        shadow_count = len(grid[grid["classification"] == "Service Shadow"])
        st.metric("Service Shadow", shadow_count)
    
    # Population affected (if available)
    if "population" in grid.columns:
        st.divider()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            good_pop = grid[grid["classification"] == "Good"]["population"].sum()
            st.metric("Pop. in Good Areas", f"{good_pop:,.0f}")
        
        with col2:
            moderate_pop = grid[grid["classification"] == "Moderate"]["population"].sum()
            st.metric("Pop. in Moderate Areas", f"{moderate_pop:,.0f}")
        
        with col3:
            shadow_pop = grid[grid["classification"] == "Service Shadow"]["population"].sum()
            st.metric("Pop. in Service Shadow", f"{shadow_pop:,.0f}")
    
    st.divider()
    
    # Classification visualization
    col1, col2 = st.columns(2)
    
    with col1:
        # Pie chart
        fig_pie = px.pie(
            values=summary.values,
            names=summary.index,
            title="Grid Cell Distribution",
            color_discrete_map={
                "Good": "#10b981",
                "Moderate": "#f59e0b",
                "Service Shadow": "#ef4444"
            }
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Bar chart
        fig_bar = px.bar(
            x=summary.index,
            y=summary.values,
            title="Service Shadow Classification",
            color=summary.index,
            color_discrete_map={
                "Good": "#10b981",
                "Moderate": "#f59e0b",
                "Service Shadow": "#ef4444"
            }
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    
    st.divider()
    
    # Detailed grid table
    st.subheader("📋 Detailed Analysis")
    
    # Select which columns to display
    display_cols = ["grid_id", "population", "classification"]
    
    # Add distance columns if available
    for col in ["hospital_distance_m", "school_distance_m", "bus_stop_distance_m"]:
        if col in grid.columns:
            display_cols.append(col)
    
    if "accessibility_score" in grid.columns:
        display_cols.append("accessibility_score")
    
    if "classification_reason" in grid.columns:
        display_cols.append("classification_reason")
    
    # Filter options
    col1, col2 = st.columns(2)
    
    with col1:
        selected_classification = st.multiselect(
            "Filter by Classification",
            ["Good", "Moderate", "Service Shadow"],
            default=["Good", "Moderate", "Service Shadow"]
        )
    
    with col2:
        sort_by = st.selectbox(
            "Sort by",
            ["Grid ID", "Population", "Accessibility Score"],
            index=1
        )
    
    # Apply filters
    filtered_grid = grid[grid["classification"].isin(selected_classification)].copy()
    
    # Sort
    if sort_by == "Population" and "population" in filtered_grid.columns:
        filtered_grid = filtered_grid.sort_values("population", ascending=False)
    elif sort_by == "Accessibility Score" and "accessibility_score" in filtered_grid.columns:
        filtered_grid = filtered_grid.sort_values("accessibility_score", ascending=True)
    else:
        filtered_grid = filtered_grid.sort_values("grid_id")
    
    # Display table
    st.dataframe(
        filtered_grid[display_cols].drop(columns=["geometry"], errors="ignore"),
        use_container_width=True,
        height=400
    )
    
    st.divider()
    
    # Export options
    st.subheader("📥 Export")
    
    csv = filtered_grid.drop(columns=["geometry"], errors="ignore").to_csv(index=False)
    st.download_button(
        "📥 Download Classification CSV",
        csv,
        "service_shadow_classification.csv",
        "text/csv",
        use_container_width=True
    )
    
    geojson = filtered_grid.to_json()
    st.download_button(
        "📥 Download Classification GeoJSON",
        geojson,
        "service_shadow_classification.geojson",
        "application/geo+json",
        use_container_width=True
    )
