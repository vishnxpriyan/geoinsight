"""
Data Validation Page

Validate all datasets used in the analysis for completeness and correctness.
"""

import streamlit as st
import pandas as pd
from utils.validation import validate_dataframe
from utils.logging import get_logger

logger = get_logger(__name__)


def render():
    """Render data validation interface."""
    
    st.title("✓ Data Validation")
    st.markdown("""
    Validation report for all datasets in your analysis.
    Each dataset must be valid before proceeding with analysis.
    """)
    
    st.divider()
    
    # Collect all datasets
    st.subheader("📊 Dataset Summary")
    
    validation_results = []
    
    # OSM datasets
    for name, frame in st.session_state.get("osm", {}).items():
        if hasattr(frame, 'columns'):
            validation_results.append({
                "dataset": name.upper(),
                "source": "OpenStreetMap",
                **validate_dataframe(frame)
            })
    
    # User-uploaded datasets
    for key in ["population", "land", "parcels"]:
        if st.session_state.get(key) is not None:
            frame = st.session_state[key]
            validation_results.append({
                "dataset": key.upper(),
                "source": "User Uploaded",
                **validate_dataframe(frame)
            })
    
    # Grid dataset
    if st.session_state.get("grid") is not None:
        frame = st.session_state["grid"]
        validation_results.append({
            "dataset": "ANALYSIS GRID",
            "source": "Generated",
            **validate_dataframe(frame)
        })
    
    if not validation_results:
        st.info("⏳ No datasets loaded. Start by selecting a study area and analyzing.")
        return
    
    # Create validation dataframe
    validation_df = pd.DataFrame(validation_results)
    
    # Display summary
    st.subheader("Validation Summary")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_datasets = len(validation_df)
        st.metric("Total Datasets", total_datasets)
    
    with col2:
        valid_datasets = len(validation_df[validation_df["valid"] == True])
        st.metric("Valid Datasets", valid_datasets)
    
    with col3:
        invalid_datasets = total_datasets - valid_datasets
        color = "red" if invalid_datasets > 0 else "green"
        st.metric("Issues Found", invalid_datasets)
    
    st.divider()
    
    # Detailed validation table
    st.subheader("📋 Detailed Validation Results")
    
    # Display table
    display_df = validation_df[[
        "dataset", "source", "records", "null_values", 
        "duplicates", "invalid_geometries", "valid"
    ]].copy()
    
    # Add status column
    display_df["status"] = display_df["valid"].apply(
        lambda x: "✅ PASS" if x else "❌ FAIL"
    )
    
    # Reorder columns
    display_df = display_df[[
        "dataset", "source", "status", "records", 
        "null_values", "duplicates", "invalid_geometries"
    ]]
    
    st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    st.divider()
    
    # Detailed messages
    st.subheader("📝 Validation Details")
    
    for idx, row in validation_df.iterrows():
        dataset_name = row["dataset"]
        messages = row.get("messages", [])
        is_valid = row["valid"]
        
        status_icon = "✅" if is_valid else "⚠️"
        
        with st.expander(f"{status_icon} {dataset_name}", expanded=not is_valid):
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Records", row.get("records", "?"))
            
            with col2:
                st.metric("Null Values", row.get("null_values", 0))
            
            with col3:
                st.metric("Duplicates", row.get("duplicates", 0))
            
            if "invalid_geometries" in row:
                st.metric("Invalid Geometries", row.get("invalid_geometries", 0))
            
            if messages:
                st.markdown("**Issues:**")
                for msg in messages:
                    st.warning(f"• {msg}")
            
            if row.get("missing_columns"):
                st.error(
                    f"**Missing Columns:** {', '.join(row['missing_columns'])}\n"
                    f"These columns are required for analysis."
                )
            
            if is_valid:
                st.success(f"✅ **{dataset_name}** is valid and ready for analysis")
    
    st.divider()
    
    # Data quality recommendations
    st.subheader("💡 Recommendations")
    
    if st.session_state.get("population") is None:
        st.info(
            "**Population Data Not Supplied**\n"
            "Upload population data in Data Sources to analyze population affected by service shadows."
        )
    
    if st.session_state.get("land") is None:
        st.info(
            "**Land/Parcel Data Not Supplied**\n"
            "Upload land-use or parcel boundaries to generate infrastructure recommendations."
        )
    
    # Data sources summary
    if st.session_state.get("sources"):
        st.divider()
        st.subheader("📦 Data Sources Summary")
        
        sources_list = []
        for dataset, info in st.session_state.get("sources", {}).items():
            sources_list.append({
                "Dataset": dataset,
                "Source": info.get("source", "Unknown"),
                "Records": info.get("records", "?"),
                "Retrieved": info.get("timestamp", "")
            })
        
        sources_df = pd.DataFrame(sources_list)
        st.dataframe(sources_df, use_container_width=True, hide_index=True)
