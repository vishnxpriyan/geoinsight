"""
Machine Learning Analysis Page

Train and evaluate ML models using real labelled training data.
No synthetic or demo data is ever used.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from services.ml_service import train_model, MODELS, predict_grid_classification
from utils.errors import handle_error, show_info, show_warning, show_success, DataError
from utils.logging import get_logger

logger = get_logger(__name__)


def render():
    """Render ML analysis interface."""
    
    st.title("🤖 Machine Learning Analysis")
    
    st.markdown("""
    Train machine learning models to predict service shadow classification.
    
    **Important**: ML models require real labelled training data. No synthetic,
    demo, or fabricated data is used. If you don't have labelled training data,
    use the rule-based GIS analysis instead.
    """)
    
    st.divider()
    
    # Model training section
    st.subheader("📚 Model Training")
    st.caption("Upload real labelled training data with features and a service shadow target label")
    
    training_file = st.file_uploader(
        "Upload Training Dataset (CSV)",
        type="csv",
        key="ml_training_file",
        help="CSV with feature columns and a target column with service shadow labels (e.g., 'Good', 'Service Shadow')"
    )
    
    if training_file:
        try:
            # Load training data
            df = pd.read_csv(training_file)
            
            st.success(f"✅ Loaded {len(df)} training records")
            
            st.write(f"**Columns**: {', '.join(df.columns)}")
            
            # Show data preview
            with st.expander("Preview Training Data"):
                st.dataframe(df.head(20), use_container_width=True)
            
            st.divider()
            
            # Feature selection
            st.subheader("⚙️ Model Configuration")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                feature_columns = st.multiselect(
                    "Select Feature Columns",
                    options=df.columns.tolist(),
                    help="Numeric columns to use as features for prediction"
                )
            
            with col2:
                target_column = st.selectbox(
                    "Select Target Column",
                    options=df.columns.tolist(),
                    help="Column containing service shadow labels"
                )
            
            with col3:
                model_type = st.selectbox(
                    "Select Model Type",
                    options=list(MODELS.keys()),
                    help="Type of ML model to train"
                )
            
            st.divider()
            
            # Validation info
            if feature_columns and target_column:
                st.subheader("📋 Data Summary")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Feature Columns", len(feature_columns))
                
                with col2:
                    st.metric("Target Column", target_column)
                
                with col3:
                    st.metric("Total Records", len(df))
                
                # Data quality check
                clean_df = df[feature_columns + [target_column]].dropna()
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Records with Complete Data", len(clean_df))
                
                with col2:
                    st.metric("Records Removed (Missing)", len(df) - len(clean_df))
                
                # Class distribution
                if target_column in df.columns:
                    st.subheader("Target Class Distribution")
                    
                    class_dist = df[target_column].value_counts()
                    
                    fig_class = px.bar(
                        x=class_dist.index,
                        y=class_dist.values,
                        title="Training Data Class Distribution",
                        labels={"x": "Class", "y": "Count"}
                    )
                    st.plotly_chart(fig_class, use_container_width=True)
                    
                    # Warn if imbalanced
                    if len(class_dist) >= 2:
                        min_class = class_dist.min()
                        max_class = class_dist.max()
                        imbalance_ratio = min_class / max_class
                        
                        if imbalance_ratio < 0.1:
                            st.warning(
                                f"⚠️ **Class Imbalance Detected**: "
                                f"Ratio is {imbalance_ratio:.1%}. "
                                f"Model performance may be affected."
                            )
                        elif imbalance_ratio < 0.3:
                            st.info(
                                f"ℹ️ **Moderate Class Imbalance**: "
                                f"Ratio is {imbalance_ratio:.1%}. Monitor performance carefully."
                            )
                
                st.divider()
                
                # Train button
                if st.button("🚀 Train Model", type="primary", use_container_width=True):
                    if not feature_columns:
                        st.error("❌ Please select at least one feature column")
                        return
                    
                    if not target_column:
                        st.error("❌ Please select a target column")
                        return
                    
                    try:
                        st.info("🔄 Training model...")
                        logger.info(
                            f"Starting ML training: {model_type}, "
                            f"features={len(feature_columns)}, samples={len(df)}"
                        )
                        
                        model, metrics = train_model(
                            df,
                            feature_columns,
                            target_column,
                            model_type
                        )
                        
                        # Store trained model
                        st.session_state.ml_model = model
                        st.session_state.ml_metrics = metrics
                        st.session_state.ml_features = feature_columns
                        st.session_state.ml_target = target_column
                        
                        show_success("✅ Model trained successfully!")
                        logger.info(f"Model training successful: accuracy={metrics['accuracy']:.3f}")
                        
                        st.rerun()
                        
                    except DataError as e:
                        handle_error(e, context="ML Training")
                    except Exception as e:
                        handle_error(e, context="ML Training")
        
        except Exception as e:
            st.error(f"❌ Could not load training file: {str(e)}")
            logger.error(f"Training file load failed: {str(e)}")
    
    st.divider()
    
    # Display trained model results
    if st.session_state.get("ml_model") is not None:
        st.subheader("✅ Trained Model Results")
        
        metrics = st.session_state.get("ml_metrics", {})
        
        # Model info
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Model Type", metrics.get("model_type", "Unknown"))
        
        with col2:
            st.metric("Accuracy", f"{metrics.get('accuracy', 0):.3f}")
        
        with col3:
            st.metric("F1 Score", f"{metrics.get('f1_score', 0):.3f}")
        
        with col4:
            st.metric("Training Samples", metrics.get("n_training_samples", "?"))
        
        st.divider()
        
        # Detailed metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Precision", f"{metrics.get('precision', 0):.3f}")
        
        with col2:
            st.metric("Recall", f"{metrics.get('recall', 0):.3f}")
        
        with col3:
            st.metric("Test Samples", metrics.get("n_test_samples", "?"))
        
        st.divider()
        
        # Confusion Matrix
        if "confusion_matrix" in metrics:
            st.subheader("Confusion Matrix")
            cm = metrics["confusion_matrix"]
            
            classes = metrics.get("classes", ["Class 0", "Class 1"])
            
            fig_cm = go.Figure(
                data=go.Heatmap(
                    z=cm,
                    x=classes,
                    y=classes,
                    colorscale="Blues"
                )
            )
            fig_cm.update_layout(
                title="Confusion Matrix",
                xaxis_title="Predicted",
                yaxis_title="Actual"
            )
            st.plotly_chart(fig_cm, use_container_width=True)
        
        # Classification report
        if "classification_report" in metrics:
            st.subheader("Classification Report")
            st.text(metrics["classification_report"])
        
        st.divider()
        
        # Apply to grid
        if st.session_state.get("grid") is not None:
            st.subheader("🎯 Apply Model to Grid")
            st.caption("Use trained model to predict service shadow for analysis grid")
            
            if st.button("🔮 Predict Grid Classification", use_container_width=True):
                try:
                    st.info("Applying model to grid cells...")
                    
                    grid = st.session_state.get("grid").copy()
                    ml_features = st.session_state.get("ml_features", [])
                    ml_model = st.session_state.get("ml_model")
                    
                    # Check if features exist in grid
                    missing_features = [f for f in ml_features if f not in grid.columns]
                    
                    if missing_features:
                        st.error(
                            f"❌ Missing features in grid: {', '.join(missing_features)}\n"
                            f"Model requires: {', '.join(ml_features)}"
                        )
                        return
                    
                    grid = predict_grid_classification(
                        grid,
                        ml_model,
                        ml_features,
                        ml_features
                    )
                    
                    st.session_state.grid = grid
                    show_success("✅ Model predictions applied to grid!")
                    
                except Exception as e:
                    handle_error(e, context="Grid Prediction")
        
        st.divider()
        
        # Model persistence
        st.subheader("💾 Model Management")
        
        if st.button("🔄 Retrain with Different Data", use_container_width=True):
            del st.session_state.ml_model
            del st.session_state.ml_metrics
            st.rerun()
    
    else:
        st.info("ℹ️ Upload training data and configure model to begin")
