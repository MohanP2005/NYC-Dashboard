"""Crime & Public Safety page component."""

import streamlit as st
import pandas as pd
import plotly.express as px
from ..utils.filters import filter_by_borough, filter_by_current_week


def _prepare_map_data(df, lat_col='latitude', lon_col='longitude', max_points=2000):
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


def show_crime_page(nypd_df, selected_boroughs):
    """Display crime and public safety page."""
    st.header("🚔 Crime & Public Safety")
    
    # Filters
    col1, col2 = st.columns(2)
    with col1:
        offense_types = st.multiselect(
            "Offense Type",
            options=nypd_df['ofns_desc'].unique().tolist() if 'ofns_desc' in nypd_df.columns and not nypd_df.empty else [],
            default=[]
        )
    
    with col2:
        show_violent_only = st.checkbox("Show Violent Crimes Only", value=False)
    
    # Filter data by borough and current week
    nypd_filtered = filter_by_borough(nypd_df, 'boro_nm', selected_boroughs)
    nypd_filtered = filter_by_current_week(nypd_filtered, 'cmplnt_fr_dt')
    
    if offense_types:
        nypd_filtered = nypd_filtered[nypd_filtered['ofns_desc'].isin(offense_types)]
    
    if show_violent_only:
        violent_crimes = ['ASSAULT', 'ROBBERY', 'RAPE', 'MURDER', 'HOMICIDE']
        if 'ofns_desc' in nypd_filtered.columns:
            nypd_filtered = nypd_filtered[
                nypd_filtered['ofns_desc'].str.contains('|'.join(violent_crimes), case=False, na=False)
            ]
    
    if nypd_filtered.empty:
        st.warning("No data available for the selected filters.")
        return
    
    # KPI Cards - Current Week
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_crimes = len(nypd_filtered)
        st.metric("Current Week Crimes", f"{total_crimes:,}")
    
    with col2:
        if not nypd_filtered.empty and 'cmplnt_fr_dt' in nypd_filtered.columns:
            nypd_dates = pd.to_datetime(nypd_filtered['cmplnt_fr_dt'], errors='coerce').dropna()
            if not nypd_dates.empty:
                days = (nypd_dates.max() - nypd_dates.min()).days + 1
                crimes_per_day = total_crimes / days if days > 0 else 0
                st.metric("Avg Crimes per Day", f"{crimes_per_day:.1f}")
            else:
                st.metric("Avg Crimes per Day", "N/A")
        else:
            st.metric("Avg Crimes per Day", "N/A")
    
    with col3:
        if 'ofns_desc' in nypd_filtered.columns:
            top_offense = nypd_filtered['ofns_desc'].value_counts().index[0] if not nypd_filtered.empty else "N/A"
            st.metric("Top Offense", top_offense[:20])
        else:
            st.metric("Top Offense", "N/A")
    
    with col4:
        # Check for shooting incidents - try multiple patterns
        shooting_count = 0
        if 'ofns_desc' in nypd_filtered.columns:
            # Check for various shooting-related terms
            shooting_patterns = ['SHOOTING', 'SHOT', 'FIREARM', 'GUN']
            shooting_mask = nypd_filtered['ofns_desc'].str.contains(
                '|'.join(shooting_patterns), case=False, na=False
            )
            shooting_count = shooting_mask.sum()
        
        # Also check if there's a separate shooting indicator column
        if shooting_count == 0 and 'suspct_age_grp' in nypd_filtered.columns:
            # Sometimes shootings are tracked differently, try checking other columns
            pass
        
        st.metric("Current Week Shooting Incidents", f"{shooting_count:,}")
    
    st.markdown("---")
    
    # Charts with improved styling
    st.subheader("Crimes by Borough")
    if 'boro_nm' in nypd_filtered.columns:
        borough_counts = nypd_filtered['boro_nm'].value_counts().reset_index()
        borough_counts.columns = ['Borough', 'Count']
        
        fig = px.bar(borough_counts, x='Borough', y='Count',
                    title="Crimes by Borough",
                    labels={'Borough': 'Borough', 'Count': 'Number of Crimes'})
        fig.update_traces(marker_color='#4ECDC4', marker_line_color='#2c3e50', marker_line_width=1)
        fig.update_layout(
            template='plotly_white',
            height=400,
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
            title=dict(font=dict(size=14)),
            margin=dict(l=50, r=20, t=50, b=50)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Top offense types
    st.subheader("Crimes by Offense Type")
    if 'ofns_desc' in nypd_filtered.columns:
        # Calculate date range for context
        date_range_text = ""
        if 'cmplnt_fr_dt' in nypd_filtered.columns:
            nypd_dates = pd.to_datetime(nypd_filtered['cmplnt_fr_dt'], errors='coerce').dropna()
            if not nypd_dates.empty:
                min_date = nypd_dates.min().date()
                max_date = nypd_dates.max().date()
                total_days = (max_date - min_date).days + 1
                date_range_text = f" (Total across {total_days:,} days: {min_date} to {max_date})"
        
        offense_counts = nypd_filtered['ofns_desc'].value_counts().head(10).reset_index()
        offense_counts.columns = ['Offense', 'Count']
        
        fig = px.bar(offense_counts, x='Count', y='Offense', orientation='h',
                    title=f"Top 10 Offense Types{date_range_text}",
                    labels={'Count': 'Total Number of Crimes', 'Offense': 'Offense Type'})
        fig.update_traces(marker_color='#45B7D1', marker_line_color='#2c3e50', marker_line_width=1)
        fig.update_layout(
            template='plotly_white',
            height=450,
            xaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
            yaxis=dict(showgrid=False),
            title=dict(font=dict(size=14)),
            margin=dict(l=200, r=50, t=80, b=50)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Map
    st.subheader("Crime Locations")
    map_data = _prepare_map_data(nypd_filtered)
    if not map_data.empty:
        st.map(map_data)
    else:
        st.info("No location data available for the selected filters.")
    
    # Download button
    st.markdown("---")
    csv = nypd_filtered.to_csv(index=False)
    st.download_button(
        label="Download Crime Data (CSV)",
        data=csv,
        file_name="nyc_crime_data.csv",
        mime="text/csv"
    )
    
    # Data source note
    st.markdown("---")
    st.markdown("""
    <div style='background-color: #f0f2f6; padding: 15px; border-radius: 5px; margin-top: 20px;'>
    <p style='margin: 0; font-size: 0.9em; color: #666;'>
    <strong>Data Source:</strong> NYPD Complaint Data from 
    <a href='https://data.cityofnewyork.us/Public-Safety/NYPD-Complaint-Data-Historic/qgea-i56i' target='_blank'>NYC Open Data</a>. 
    Data is cached for 1 hour and may have processing delays. Geographic coordinates may be approximate.
    </p>
    </div>
    """, unsafe_allow_html=True)
