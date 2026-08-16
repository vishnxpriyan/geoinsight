"""
Accessibility Analysis Page

Calculate real accessibility metrics using actual road networks.
"""

import streamlit as st
import time
from services.gis_service import create_grid, attach_population
from services.accessibility_service import calculate_accessibility
from services.osm_service import fetch_live_data
from utils.errors import handle_error, show_info, show_warning, show_success
from utils.logging import get_logger

logger = get_logger(__name__)


def render():
    """Render accessibility analysis interface."""
    
    st.title("🎯 Accessibility Analysis")
    st.markdown("""
    Calculate real accessibility metrics for each grid cell using actual road networks
    from OpenStreetMap.
    """)
    
    # Check prerequisites
    if st.session_state.get("boundary") is None:
        st.error("❌ Please select a study area first")
        if st.button("Go to Location Selection"):
            st.session_state["page"] = "Location Selection"
            st.rerun()
        return
    
    st.divider()
    
    # Service selection
    st.subheader("⚙️ Configuration")
    
    col1, col2 = st.columns(2)
    
    with col1:
        service = st.selectbox(
            "Select Primary Service to Analyze",
            ["Hospital", "School", "Bus Stop", "All Services"],
            help="Will analyze accessibility to this service type"
        )
    
    with col2:
        grid_size_options = {
            "500 m": 500,
            "1 km": 1000,
            "2 km": 2000,
            "5 km": 5000
        }
        grid_size_label = st.select_slider(
            "Analysis Grid Cell Size",
            options=list(grid_size_options.keys()),
            value="1 km",
            help="Larger cells = broader analysis, smaller = finer detail"
        )
        grid_size_m = grid_size_options[grid_size_label]
    
    st.divider()
    
    # Accessibility weights
    st.subheader("⚖️ Accessibility Weights")
    st.caption("Define how important each service type is to overall accessibility")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        weight_hospital = st.slider(
            "Hospital Weight",
            0, 100, 50,
            help="Importance of hospital accessibility"
        )
    
    with col2:
        weight_school = st.slider(
            "School Weight",
            0, 100, 30,
            help="Importance of school accessibility"
        )
    
    with col3:
        weight_bus = st.slider(
            "Bus Stop Weight",
            0, 100, 20,
            help="Importance of bus stop accessibility"
        )
    
    total_weight = weight_hospital + weight_school + weight_bus
    
    if total_weight == 0:
        st.warning("⚠️ At least one weight must be greater than zero")
    else:
        st.info(f"Total weight: {total_weight} (normalized automatically)")
    
    weights = {
        "Hospital": weight_hospital,
        "School": weight_school,
        "Bus Stop": weight_bus
    }
    
    st.divider()
    
    # Control buttons
    st.subheader("🚀 Run Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        refresh_data = st.button(
            "🔄 Refresh Live Data",
            help="Re-download current OpenStreetMap data",
            use_container_width=True
        )
    
    with col2:
        run_analysis = st.button(
            "📊 Run Full Analysis",
            type="primary",
            help="Calculate grid, fetch data, and compute accessibility",
            use_container_width=True
        )
    
    st.divider()
    
    # Execute analysis
    if run_analysis or refresh_data:
        if total_weight == 0:
            st.error("❌ Set at least one weight to non-zero before running analysis")
            return
        
        try:
            progress = st.progress(0, text="Starting analysis...")
            
            # Step 1: Fetch live data
            progress.progress(10, text="📍 Fetching study area boundaries...")
            logger.info(f"Study area: {st.session_state.get('location_label')}")
            
            progress.progress(20, text="🌐 Retrieving OpenStreetMap data...")
            osm_data = fetch_live_data(st.session_state.boundary, service)
            st.session_state.osm = osm_data
            
            # Log retrieval results
            for data_type, data in osm_data.items():
                if hasattr(data, '__len__') and data_type != "roads":
                    logger.info(f"{data_type}: {len(data)} records")
            
            # Step 2: Create grid
            progress.progress(40, text="📐 Creating analysis grid...")
            grid = create_grid(st.session_state.boundary, grid_size_m)
            logger.info(f"Grid created: {len(grid)} cells")
            
            # Step 3: Attach population if available
            if st.session_state.get("population") is not None:
                progress.progress(50, text="👥 Attaching population data...")
                grid = attach_population(
                    grid,
                    st.session_state.population,
                    st.session_state.get("population_value", "population")
                )
                logger.info(f"Population attached: {grid['population'].sum():.0f} total")
            else:
                grid["population"] = 0.0
                show_warning(
                    "Population data not provided - population analysis unavailable"
                )
            
            # Step 4: Calculate accessibility
            progress.progress(70, text="🛣️ Calculating road-network accessibility...")
            logger.info("Starting accessibility calculation...")
            grid = calculate_accessibility(grid, osm_data, osm_data["roads"], weights)
            
            # Save grid
            st.session_state.grid = grid
            st.session_state.service = service
            st.session_state.weights = weights
            st.session_state.grid_size = grid_size_m
            
            # Update sources
            osm_record_count = sum(
                len(v) for k, v in osm_data.items()
                if hasattr(v, '__len__') and k != "roads"
            )
            st.session_state.sources["OpenStreetMap"] = {
                "source": "OpenStreetMap / Overpass API",
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                "records": osm_record_count
            }
            
            progress.progress(100, text="✅ Analysis complete!")
            time.sleep(1)
            progress.empty()
            
            show_success("Accessibility analysis completed successfully!")
            logger.info("Accessibility analysis completed")
            
        except Exception as e:
            progress.empty()
            handle_error(e, context="Accessibility Analysis")
            return
    
    st.divider()
    
    # Display results
    st.subheader("📊 Analysis Results")
    
    grid = st.session_state.get("grid")
    
    if grid is not None and len(grid) > 0:
        st.success(f"✅ Analysis available: {len(grid)} grid cells analyzed")
        
        # Summary statistics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Grid Cells", len(grid))
        
        with col2:
            if "population" in grid.columns:
                st.metric("Total Population", f"{grid['population'].sum():,.0f}")
            else:
                st.metric("Population", "Not loaded")
        
        with col3:
            if "accessibility_score" in grid.columns:
                avg_score = grid["accessibility_score"].mean()
                st.metric("Avg Accessibility Score", f"{avg_score:.1f}/100")
            else:
                st.metric("Accessibility", "Not calculated")
        
        with col4:
            if "hospital_distance_m" in grid.columns:
                avg_hosp = grid["hospital_distance_m"].mean()
                st.metric("Avg Hospital Distance", f"{avg_hosp/1000:.1f} km")
            else:
                st.metric("Nearest Hospital", "Not calculated")
        
        # Detailed grid data
        st.subheader("Grid Details")
        
        display_columns = [
            "grid_id", "population",
            "hospital_distance_m", "school_distance_m", "bus_stop_distance_m",
            "accessibility_score"
        ]
        
        available_columns = [c for c in display_columns if c in grid.columns]
        
        st.dataframe(
            grid[available_columns],
            use_container_width=True,
            height=400
        )
        
    else:
        st.info("⏳ Run analysis to calculate accessibility metrics")
