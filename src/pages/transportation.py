"""Transportation page component."""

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


def show_transportation_page(mta_df, collisions_df, selected_boroughs):
    """Display transportation page."""
    st.header("🚇 Transportation")
    
    # Filter data by borough and current week
    mta_filtered = mta_df.copy()
    mta_filtered = filter_by_current_week(mta_filtered, 'transit_timestamp')
    
    collisions_filtered = collisions_df.copy()
    if not collisions_filtered.empty and 'borough' in collisions_filtered.columns:
        collisions_filtered = filter_by_borough(collisions_filtered, 'borough', selected_boroughs)
    collisions_filtered = filter_by_current_week(collisions_filtered, 'crash_date')
    
    # Subway Ridership Section
    st.subheader("Subway Ridership")
    
    if not mta_filtered.empty and 'ridership' in mta_filtered.columns:
        # Top Stations
        st.markdown("**Top Stations**")
        if 'station_complex' in mta_filtered.columns:
            station_ridership = mta_filtered.groupby('station_complex')['ridership'].sum().reset_index()
            station_ridership = station_ridership.sort_values('ridership', ascending=False).head(10)
            
            # Simplify station names - remove subway line info in parentheses
            station_ridership['station_simple'] = station_ridership['station_complex'].apply(
                lambda x: x.split('(')[0].strip() if '(' in str(x) else str(x)
            )
            
            fig = px.bar(station_ridership, x='ridership', y='station_simple', orientation='h',
                        title="Top 10 Stations by Ridership (Current Week)",
                        labels={'ridership': 'Ridership', 'station_simple': 'Station'})
            fig.update_traces(marker_color='#45B7D1', marker_line_color='#2c3e50', marker_line_width=1)
            fig.update_layout(
                template='plotly_white',
                height=400,
                xaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
                yaxis=dict(showgrid=False),
                title=dict(font=dict(size=14)),
                margin=dict(l=120, r=50, t=50, b=50)
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("MTA ridership data not available for the selected period.")
    
    st.markdown("---")
    
    # Collisions Section
    st.subheader("Motor Vehicle Collisions")
    
    if not collisions_filtered.empty:
        # Severity filter
        severity = st.radio("Filter by Severity", ["All", "Injuries", "Fatalities"], horizontal=True)
        
        if severity == "Injuries":
            collisions_filtered = collisions_filtered[
                collisions_filtered.get('number_of_persons_injured', 0) > 0
            ]
        elif severity == "Fatalities":
            collisions_filtered = collisions_filtered[
                collisions_filtered.get('number_of_persons_killed', 0) > 0
            ]
        
        # KPI Cards - Current Week
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_crashes = len(collisions_filtered)
            st.metric("Current Week Crashes", f"{total_crashes:,}")
        
        with col2:
            total_injuries = collisions_filtered.get('number_of_persons_injured', pd.Series([0])).sum()
            st.metric("Current Week Injuries", f"{int(total_injuries):,}")
        
        with col3:
            total_fatalities = collisions_filtered.get('number_of_persons_killed', pd.Series([0])).sum()
            st.metric("Current Week Fatalities", f"{int(total_fatalities):,}")
        
        # Crashes per day chart
        st.markdown("**Crashes Per Day**")
        if 'crash_date' in collisions_filtered.columns:
            crashes_daily = collisions_filtered.copy()
            crashes_daily['date'] = pd.to_datetime(crashes_daily['crash_date'], errors='coerce')
            crashes_daily = crashes_daily.dropna(subset=['date'])
            if not crashes_daily.empty:
                crashes_daily['day_of_week'] = crashes_daily['date'].dt.day_name()
                crashes_timeseries = crashes_daily.groupby('day_of_week').size().reset_index(name='count')
                
                # Order days of the week
                days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                crashes_timeseries['day_of_week'] = pd.Categorical(crashes_timeseries['day_of_week'], categories=days_order, ordered=True)
                crashes_timeseries = crashes_timeseries.sort_values('day_of_week')
                
                # Ensure all days are present, even with 0 crashes
                complete_days = pd.DataFrame({'day_of_week': days_order})
                crashes_timeseries = complete_days.merge(crashes_timeseries, on='day_of_week', how='left')
                crashes_timeseries['count'] = crashes_timeseries['count'].fillna(0)
                crashes_timeseries = crashes_timeseries.sort_values('day_of_week')
                
                fig = px.bar(crashes_timeseries, x='day_of_week', y='count',
                             title="Crashes Per Day",
                             labels={'day_of_week': 'Day of Week', 'count': 'Number of Crashes'})
                fig.update_traces(marker_color='#FF6B6B', marker_line_color='#2c3e50', marker_line_width=1)
                fig.update_layout(
                    template='plotly_white',
                    height=400,
                    showlegend=False,
                    xaxis=dict(
                        showgrid=True, 
                        gridcolor='rgba(128,128,128,0.2)',
                        title="Day of Week",
                        categoryorder='array',
                        categoryarray=days_order
                    ),
                    yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
                    title=dict(font=dict(size=14)),
                    margin=dict(l=50, r=20, t=50, b=50)
                )
                st.plotly_chart(fig, use_container_width=True)
        
        # Borough chart in a new row
        st.markdown("**Crashes by Borough**")
        if 'borough' in collisions_filtered.columns:
            borough_crashes = collisions_filtered['borough'].value_counts().reset_index()
            borough_crashes.columns = ['Borough', 'Count']
            
            fig = px.bar(borough_crashes, x='Borough', y='Count',
                        title="Crashes by Borough",
                        labels={'Borough': 'Borough', 'Count': 'Number of Crashes'})
            fig.update_traces(marker_color='#FF6B6B', marker_line_color='#2c3e50', marker_line_width=1)
            fig.update_layout(
                template='plotly_white',
                height=350,
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
                title=dict(font=dict(size=14)),
                margin=dict(l=50, r=20, t=50, b=50)
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Map
        st.markdown("**Crash Locations**")
        map_data = _prepare_map_data(collisions_filtered)
        if not map_data.empty:
            st.map(map_data)
        else:
            st.info("No location data available for the selected filters.")
    else:
        st.info("Collision data not available for the selected period.")
    
    # Data source note
    st.markdown("---")
    st.markdown("""
    <div style='background-color: #f0f2f6; padding: 15px; border-radius: 5px; margin-top: 20px;'>
    <p style='margin: 0; font-size: 0.9em; color: #666;'>
    <strong>Data Sources:</strong> MTA Subway Ridership from 
    <a href='https://data.ny.gov/Transportation/MTA-Subway-Hourly-Ridership-Beginning-February-202/wujg-7c2s' target='_blank'>NY State Open Data</a> and 
    Motor Vehicle Collisions from 
    <a href='https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95' target='_blank'>NYC Open Data</a>. 
    Data is cached for 1 hour and may have processing delays. Geographic coordinates may be approximate.
    </p>
    </div>
    """, unsafe_allow_html=True)
