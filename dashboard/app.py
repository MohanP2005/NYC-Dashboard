"""
NYC Public Data Dashboard – Crime, Quality of Life, Transit, Housing

A comprehensive Streamlit dashboard for exploring New York City public data
from NYC Open Data, MTA, and other official sources.

Main application entry point.
"""

import streamlit as st
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingest import (
    load_nypd_complaint_data,
    load_311_data,
    load_mta_ridership_data,
    load_collision_data,
    load_housing_data,
    load_demographics_data,
)
from src.pages import (
    show_overview_page,
    show_crime_page,
    show_311_page,
    show_transportation_page,
    show_housing_page,
)

# Page configuration
st.set_page_config(
    page_title="NYC Public Data Dashboard",
    page_icon="🗽",
    layout="wide",
    initial_sidebar_state="expanded"
)


def main():
    """Main application function."""
    st.title("🗽 NYC Public Data Dashboard")
    st.markdown("Explore crime, quality of life, transportation, and housing data for New York City")
    
    # Sidebar navigation and filters
    st.sidebar.header("Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["Overview", "Crime & Public Safety", "311 Quality of Life", 
         "Transportation", "Housing & Demographics"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.header("Global Filters")
    
    # Load data
    with st.spinner("Loading data..."):
        nypd_df = load_nypd_complaint_data()
        complaints_311_df = load_311_data()
        mta_df = load_mta_ridership_data()
        collisions_df = load_collision_data()
        housing_df = load_housing_data()
        demographics_df = load_demographics_data()
    
    # Borough filter
    boroughs = ["Manhattan", "Brooklyn", "Queens", "Bronx", "Staten Island"]
    selected_boroughs = st.sidebar.multiselect(
        "Boroughs",
        options=boroughs,
        default=boroughs
    )
    
    # Route to appropriate page
    if page == "Overview":
        show_overview_page(nypd_df, complaints_311_df, mta_df, collisions_df, selected_boroughs)
    elif page == "Crime & Public Safety":
        show_crime_page(nypd_df, selected_boroughs)
    elif page == "311 Quality of Life":
        show_311_page(complaints_311_df, selected_boroughs)
    elif page == "Transportation":
        show_transportation_page(mta_df, collisions_df, selected_boroughs)
    elif page == "Housing & Demographics":
        show_housing_page(housing_df, demographics_df, selected_boroughs)
    
    # About section in sidebar
    st.sidebar.markdown("---")
    with st.sidebar.expander("About & Methodology"):
        st.markdown("""
        **Data Sources:**
        - NYPD Complaint Data (NYC Open Data)
        - 311 Service Requests (NYC Open Data)
        - MTA Subway Ridership (NY State Open Data)
        - Motor Vehicle Collisions (NYC Open Data)
        - DOB Building Permits (NYC Open Data)
        
        **Limitations:**
        - Data may have processing delays
        - Some datasets are sampled for performance
        - Geographic coordinates may be approximate
        
        **Last Updated:** Data is cached for 1 hour
        """)


if __name__ == "__main__":
    main()

