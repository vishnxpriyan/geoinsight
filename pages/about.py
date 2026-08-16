"""
About Page

Project information, methodology, and disclaimer.
"""

import streamlit as st


def render():
    """Render about page."""
    
    st.title("ℹ️ About GeoInsight AI")
    
    st.markdown("""
    ## Project Overview
    
    **GeoInsight AI** is a decision-support system for identifying underserved geographic
    areas and recommending infrastructure development sites based on real spatial data analysis.
    
    This is an **evidence-based planning tool** that combines geographic information systems (GIS),
    network analysis, and machine learning to support infrastructure decision-making.
    """)
    
    st.divider()
    
    st.subheader("🎯 Problem Statement")
    
    st.markdown("""
    Many developing regions face:
    - **Service gaps**: Essential public services (hospitals, schools, transport) are unevenly distributed
    - **Underserved populations**: Remote and marginalized communities lack adequate access
    - **Poor data integration**: Decisions are often made without integrated spatial analysis
    - **Lack of transparency**: Infrastructure planning lacks explainable decision criteria
    
    **GeoInsight AI** addresses these challenges through transparent, data-driven spatial analysis.
    """)
    
    st.divider()
    
    st.subheader("🔍 Methodology")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### Geographic Information System (GIS)
        - Grid-based analysis of study area
        - Spatial overlay and intersection
        - CRS management and projections
        - Area-weighted population allocation
        """)
    
    with col2:
        st.markdown("""
        ### Network Analysis
        - OpenStreetMap road network
        - Dijkstra shortest-path algorithm
        - Road-network distance (not straight-line)
        - Facility accessibility mapping
        """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### Service Shadow Detection
        - Accessibility metrics per service
        - Configurable thresholds
        - Population-aware classification
        - Transparent rule-based logic
        """)
    
    with col2:
        st.markdown("""
        ### Machine Learning
        - Supervised classification (user-provided labels)
        - Decision Tree, Random Forest, Logistic Regression
        - Cross-validation and metrics
        - Feature importance explanation
        """)
    
    st.divider()
    
    st.subheader("📊 Data Sources")
    
    st.markdown("""
    | Data Type | Source | Usage |
    |-----------|--------|-------|
    | **Road Network** | OpenStreetMap | Network distance calculation |
    | **Facilities** | OpenStreetMap | Hospital, School, Bus Stop locations |
    | **Land/Parcels** | User Supplied | Candidate site analysis |
    | **Population** | User Supplied | Population-weighted analysis |
    | **Training Labels** | User Supplied | ML model training |
    
    **Important**: GeoInsight AI uses **only real data**. No synthetic, demo, or fabricated data
    is used in any analysis.
    """)
    
    st.divider()
    
    st.subheader("🛠️ Technology Stack")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        **Backend**
        - Python 3.12+
        - GeoPandas (GIS)
        - Shapely (Geometry)
        - Scikit-learn (ML)
        """)
    
    with col2:
        st.markdown("""
        **Data**
        - OSMnx (OpenStreetMap)
        - NetworkX (Network)
        - Pandas (Tabular)
        - Folium (Mapping)
        """)
    
    with col3:
        st.markdown("""
        **Frontend**
        - Streamlit (UI)
        - Plotly (Visualization)
        - Folium/Leaflet (Maps)
        - Streamlit Folium
        """)
    
    st.divider()
    
    st.subheader("⚠️ Important Disclaimer")
    
    st.markdown("""
    ### Data Quality & Limitations
    
    **GeoInsight AI results depend on:**
    1. **Data availability**: Some services may be incompletely mapped in OpenStreetMap
    2. **Accuracy**: Road network may not reflect all access routes or barriers
    3. **Timeliness**: Results reflect current data; conditions may change
    4. **User data**: Population and land data quality affects recommendations
    
    ### Candidate Sites Are NOT Legal Determinations
    
    Recommended candidate locations are **spatial suitability indicators only**. They do NOT imply:
    - Legal ownership of land
    - Zoning permission for proposed use
    - Environmental suitability or clearance
    - Construction feasibility
    - Government authorization
    
    **Before implementation**, verify:
    - Land title and ownership through official registry
    - Zoning classification with planning authority
    - Environmental impact assessment
    - All required government approvals
    - Community consultation and consent
    
    ### Responsible Use
    
    This system is designed for:
    - Evidence-based decision support
    - Planning and strategic discussions
    - Identifying underserved areas
    - Generating candidate locations for further evaluation
    
    It is NOT appropriate for:
    - Binding legal or policy decisions without expert review
    - Determining individual land rights or property claims
    - Replacing statutory planning processes
    - Overriding community preferences
    """)
    
    st.divider()
    
    st.subheader("📝 License & Attribution")
    
    st.markdown("""
    ### Data Attribution
    
    - **OpenStreetMap data** ©️ OpenStreetMap contributors, licensed under ODbL
    - **Code** Available under appropriate open source license
    
    ### How to Cite
    
    If you use GeoInsight AI in research or decision-making:
    
    > GeoInsight AI v1.0 - AI-Powered Public Service Accessibility & Infrastructure Planning
    > Accessed [DATE] from [LOCATION]
    
    ### Credits
    
    Built with:
    - Python ecosystem (GeoPandas, Shapely, Scikit-learn)
    - OpenStreetMap community
    - Streamlit framework
    """)
    
    st.divider()
    
    st.subheader("📞 Contact & Support")
    
    st.markdown("""
    For questions, feedback, or issues:
    - Review the methodology documentation
    - Check data validation results before analysis
    - Verify all thresholds and weights match your context
    - Consult with domain experts for critical decisions
    """)
