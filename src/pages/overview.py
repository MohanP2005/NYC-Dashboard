"""Overview page component."""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from ..utils.filters import filter_by_borough, filter_by_current_week


def _prepare_map_data(df, lat_col='latitude', lon_col='longitude', max_points=1000):
    """Prepare map data by ensuring coordinates are numeric and sampling if needed."""
    if df.empty or lat_col not in df.columns or lon_col not in df.columns:
        return pd.DataFrame()
    
    map_data = df[[lat_col, lon_col]].copy()
    map_data = map_data.dropna()
    
    # Ensure numeric
    map_data[lat_col] = pd.to_numeric(map_data[lat_col], errors='coerce')
    map_data[lon_col] = pd.to_numeric(map_data[lon_col], errors='coerce')
    map_data = map_data.dropna()
    
    if map_data.empty:
        return pd.DataFrame()
    
    # Sample if too large
    if len(map_data) > max_points:
        map_data = map_data.sample(max_points)
    
    return map_data.rename(columns={lat_col: 'lat', lon_col: 'lon'})


def show_overview_page(nypd_df, complaints_311_df, mta_df, collisions_df, selected_boroughs):
    """Display overview page with high-level KPIs."""
    st.header("📊 Overview")
    
    # Get current week range for display
    from ..utils.filters import get_current_week_range
    week_start, week_end = get_current_week_range()
    
    # Filter data by borough and current week
    nypd_filtered = filter_by_borough(nypd_df, 'boro_nm', selected_boroughs)
    nypd_filtered = filter_by_current_week(nypd_filtered, 'cmplnt_fr_dt')
    
    complaints_filtered = filter_by_borough(complaints_311_df, 'borough', selected_boroughs)
    complaints_filtered = filter_by_current_week(complaints_filtered, 'created_date')
    
    mta_filtered = mta_df.copy()
    mta_filtered = filter_by_current_week(mta_filtered, 'transit_timestamp')
    
    collisions_filtered = collisions_df.copy()
    if not collisions_filtered.empty and 'borough' in collisions_filtered.columns:
        collisions_filtered = filter_by_borough(collisions_filtered, 'borough', selected_boroughs)
    collisions_filtered = filter_by_current_week(collisions_filtered, 'crash_date')
    
    # Show current week range
    st.caption(f"📅 Current Week: {week_start.strftime('%B %d')} - {week_end.strftime('%B %d, %Y')}")
    
    # KPI Cards - Current Week Totals
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_crimes = len(nypd_filtered) if not nypd_filtered.empty else 0
        st.metric("Current Week Crimes", f"{total_crimes:,}")
    
    with col2:
        total_311 = len(complaints_filtered) if not complaints_filtered.empty else 0
        st.metric("Current Week 311 Complaints", f"{total_311:,}")
    
    with col3:
        if not mta_filtered.empty and 'ridership' in mta_filtered.columns:
            total_ridership = mta_filtered['ridership'].sum()
            st.metric("Current Week Ridership", f"{total_ridership:,.0f}")
        else:
            st.metric("Current Week Ridership", "N/A")
    
    with col4:
        total_crashes = len(collisions_filtered) if not collisions_filtered.empty else 0
        st.metric("Current Week Crashes", f"{total_crashes:,}")
    
    with col5:
        if not collisions_filtered.empty:
            total_fatalities = collisions_filtered.get('number_of_persons_killed', pd.Series([0])).sum()
            st.metric("Current Week Fatalities", f"{int(total_fatalities):,}")
        else:
            st.metric("Current Week Fatalities", "0")
    
    st.markdown("---")
    
    # Data availability info
    with st.expander("📊 Data Availability & Diagnostics"):
        st.write(f"**Current Week Range:** {week_start} to {week_end}")
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        with col1:
            if not nypd_df.empty:
                st.write(f"**Crimes (All Data):** {len(nypd_df):,} records")
                if 'cmplnt_fr_dt' in nypd_df.columns:
                    nypd_all_dates = pd.to_datetime(nypd_df['cmplnt_fr_dt'], errors='coerce').dropna()
                    if not nypd_all_dates.empty:
                        st.write(f"Available: {nypd_all_dates.min().date()} to {nypd_all_dates.max().date()}")
                st.write(f"**Current Week:** {len(nypd_filtered):,} records")
                if not nypd_filtered.empty and 'cmplnt_fr_dt' in nypd_filtered.columns:
                    nypd_dates = pd.to_datetime(nypd_filtered['cmplnt_fr_dt'], errors='coerce').dropna()
                    if not nypd_dates.empty:
                        st.write(f"Date range: {nypd_dates.min().date()} to {nypd_dates.max().date()}")
            else:
                st.write("**Crimes:** No data loaded")
        
        with col2:
            if not complaints_311_df.empty:
                st.write(f"**311 Complaints (All Data):** {len(complaints_311_df):,} records")
                if 'created_date' in complaints_311_df.columns:
                    complaints_all_dates = pd.to_datetime(complaints_311_df['created_date'], errors='coerce').dropna()
                    if not complaints_all_dates.empty:
                        st.write(f"Available: {complaints_all_dates.min().date()} to {complaints_all_dates.max().date()}")
                st.write(f"**Current Week:** {len(complaints_filtered):,} records")
                if not complaints_filtered.empty and 'created_date' in complaints_filtered.columns:
                    complaints_dates = pd.to_datetime(complaints_filtered['created_date'], errors='coerce').dropna()
                    if not complaints_dates.empty:
                        st.write(f"Date range: {complaints_dates.min().date()} to {complaints_dates.max().date()}")
            else:
                st.write("**311 Complaints:** No data loaded")
        
        with col3:
            if not mta_df.empty:
                st.write(f"**Ridership (All Data):** {len(mta_df):,} records")
                if 'transit_timestamp' in mta_df.columns:
                    mta_all_dates = pd.to_datetime(mta_df['transit_timestamp'], errors='coerce').dropna()
                    if not mta_all_dates.empty:
                        st.write(f"Available: {mta_all_dates.min().date()} to {mta_all_dates.max().date()}")
                st.write(f"**Current Week:** {len(mta_filtered):,} records")
                if not mta_filtered.empty and 'transit_timestamp' in mta_filtered.columns:
                    mta_dates = pd.to_datetime(mta_filtered['transit_timestamp'], errors='coerce').dropna()
                    if not mta_dates.empty:
                        st.write(f"Date range: {mta_dates.min().date()} to {mta_dates.max().date()}")
            else:
                st.write("**Ridership:** No data loaded")
    
    st.markdown("---")
    
    # Crime hotspots map (sample for performance)
    if not nypd_filtered.empty:
        map_data = _prepare_map_data(nypd_filtered)
        if not map_data.empty:
            st.subheader("Crime Hotspots")
            st.map(map_data)
    
    # Data source note
    st.markdown("---")
    st.markdown("""
    <div style='background-color: #f0f2f6; padding: 15px; border-radius: 5px; margin-top: 20px;'>
    <p style='margin: 0; font-size: 0.9em; color: #666;'>
    <strong>Data Sources:</strong> NYPD Complaint Data, 311 Service Requests, MTA Subway Ridership, 
    Motor Vehicle Collisions, and DOB Building Permits from 
    <a href='https://opendata.cityofnewyork.us' target='_blank'>NYC Open Data</a> and 
    <a href='https://data.ny.gov' target='_blank'>NY State Open Data</a>. 
    Data is cached for 1 hour and may have processing delays. Charts show all available data.
    </p>
    </div>
    """, unsafe_allow_html=True)
