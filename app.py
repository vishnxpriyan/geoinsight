import streamlit as st
from pages import home, location, data_sources, validation, accessibility, service_shadow, ml_analysis, explainable_ai, recommendations, map_view, reports, about

st.set_page_config(page_title="GeoInsight AI", page_icon="🗺️", layout="wide")
st.markdown("""<style>.block-container{max-width:1400px;padding-top:2rem} [data-testid='stSidebar']{background:#081a33} [data-testid='stSidebar'] *{color:#eef6ff}</style>""",unsafe_allow_html=True)
if "sources" not in st.session_state: st.session_state.sources={}
PAGES={"Home":home,"Location Selection":location,"Data Sources":data_sources,"Data Validation":validation,"Accessibility Analysis":accessibility,"Service Shadow Analysis":service_shadow,"ML Analysis":ml_analysis,"Explainable AI":explainable_ai,"Infrastructure Recommendation":recommendations,"Interactive Map":map_view,"Reports":reports,"About":about}
with st.sidebar:
    st.title("GeoInsight AI")
    selected=st.radio("Navigation",list(PAGES),index=list(PAGES).index(st.session_state.get("page","Home")))
    st.caption("Real data only · OSM + user datasets")
st.session_state.page=selected
PAGES[selected].render()
