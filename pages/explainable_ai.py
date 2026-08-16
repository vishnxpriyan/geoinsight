"""
Explainable AI Page

Explain why a grid cell is classified as a service shadow.
Provides both rule-based GIS explanations and ML model explanations.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from services.explainability_service import (
    explain_grid_classification_rule_based,
    explain_model_prediction,
    explain_grid_features,
    create_feature_mapping
)
from utils.logging import get_logger

logger = get_logger(__name__)


def render():
    """Render explainability interface."""
    
    st.title("🔍 Explainable Analysis")
    st.markdown("""
    Understand why specific grid cells are classified as service shadows.
    
    - **Rule-based explanation**: Shows GIS factors contributing to classification
    - **ML explanation**: Shows feature contributions from trained models (if available)
    """)
    
    # Check if grid exists
    if st.session_state.get("grid") is None:
        st.error("❌ Please run accessibility analysis first")
        return
    
    grid = st.session_state.get("grid")
    
    if "classification" not in grid.columns:
        st.error("❌ Please run service shadow classification first")
        return
    
    st.divider()
    
    # Grid selection
    st.subheader("📍 Select Grid Cell to Explain")
    
    # Get grid IDs
    grid_ids = sorted(grid["grid_id"].unique())
    
    selected_grid_id = st.selectbox(
        "Choose a grid cell:",
        grid_ids,
        help="Select the grid cell you want to understand"
    )
    
    # Get the selected row
    selected_row = grid[grid["grid_id"] == selected_grid_id].iloc[0]
    
    st.divider()
    
    # Display classification
    st.subheader(f"Grid Cell: {selected_grid_id}")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        classification = selected_row.get("classification", "Unknown")
        color = {
            "Good": "green",
            "Moderate": "orange",
            "Service Shadow": "red"
        }.get(classification, "gray")
        
        st.metric("Classification", classification)
    
    with col2:
        if "accessibility_score" in selected_row:
            score = selected_row["accessibility_score"]
            st.metric("Accessibility Score", f"{score:.1f}/100")
    
    with col3:
        if "population" in selected_row:
            pop = selected_row["population"]
            st.metric("Population", f"{pop:,.0f}")
    
    st.divider()
    
    # Rule-based explanation
    st.subheader("📊 GIS-Based Analysis")
    st.caption("Rule-based explanation using spatial accessibility metrics")
    
    # Generate explanation
    explanation = explain_grid_classification_rule_based(selected_row)
    
    # Display main reason
    st.markdown(f"**Why is this {classification}?**")
    
    if "classification_reason" in selected_row:
        st.info(selected_row["classification_reason"])
    
    # Display contributing factors
    st.markdown("**Contributing Factors:**")
    
    factors_df = pd.DataFrame(explanation.get("factors", []))
    
    if not factors_df.empty:
        for _, factor in factors_df.iterrows():
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"**{factor['factor']}**")
                st.caption(factor['contribution'])
            
            with col2:
                st.code(str(factor['value']))
    
    st.divider()
    
    # ML explanation (if model available)
    if st.session_state.get("ml_model") is not None:
        st.subheader("🤖 Machine Learning Explanation")
        st.caption("Feature importance from trained ML model")
        
        ml_model = st.session_state.get("ml_model")
        ml_features = st.session_state.get("ml_features", [])
        
        ml_explanation = explain_model_prediction(selected_row, ml_model, ml_features)
        
        # Display prediction
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric(
                "ML Prediction",
                ml_explanation.get("prediction", "N/A")
            )
        
        with col2:
            confidence = ml_explanation.get("confidence", 0)
            st.metric("Model Confidence", f"{confidence:.1%}")
        
        # Feature importance
        if ml_explanation.get("feature_importances"):
            st.markdown("**Feature Importance (Top Factors):**")
            
            feature_data = ml_explanation["feature_importances"][:5]  # Top 5
            
            # Create bar chart
            importance_df = pd.DataFrame([
                {
                    "Feature": f["feature"],
                    "Importance": f["importance"],
                    "Value": f["value"]
                }
                for f in feature_data
            ])
            
            fig_importance = go.Figure(
                data=go.Bar(
                    y=importance_df["Feature"],
                    x=importance_df["Importance"],
                    orientation="h",
                    marker=dict(color="steelblue")
                )
            )
            fig_importance.update_layout(
                title="Top Contributing Factors",
                xaxis_title="Importance",
                yaxis_title="Feature",
                height=300
            )
            st.plotly_chart(fig_importance, use_container_width=True)
            
            # Display details
            for f in feature_data:
                st.markdown(
                    f"• **{f['feature']}** (importance: {f['importance']:.3f}) = {f['value']}"
                )
        
        st.divider()
    
    # All features
    st.subheader("📋 All Grid Cell Features")
    
    feature_mapping = create_feature_mapping()
    
    features_df = explain_grid_features(selected_row, feature_mapping)
    
    st.dataframe(
        features_df,
        use_container_width=True,
        hide_index=True
    )
    
    st.divider()
    
    # Export explanation
    st.subheader("💾 Export")
    
    explanation_text = f"""
# Explanation for {selected_grid_id}

## Classification
**Type**: {classification}

## Accessibility Metrics
- Accessibility Score: {selected_row.get("accessibility_score", "N/A")}/100
- Population: {selected_row.get("population", "N/A")}

## Contributing Factors
{explanation.get("classification_reason", "See factors below")}

## Feature Values
"""
    
    for _, factor in factors_df.iterrows():
        explanation_text += f"\n- {factor['factor']}: {factor['value']}"
    
    st.download_button(
        "📥 Download Explanation (Text)",
        explanation_text,
        f"explanation_{selected_grid_id}.txt",
        "text/plain",
        use_container_width=True
    )
    
    # Export as JSON
    import json
    explanation_json = json.dumps(explanation, indent=2, default=str)
    
    st.download_button(
        "📥 Download Explanation (JSON)",
        explanation_json,
        f"explanation_{selected_grid_id}.json",
        "application/json",
        use_container_width=True
    )
