"""311 Quality of Life page component."""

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


def show_311_page(complaints_311_df, selected_boroughs):
    """Display 311 quality of life page."""
    st.header("📞 311 Quality of Life")
    
    # Filter data by borough and current week
    complaints_filtered = filter_by_borough(complaints_311_df, 'borough', selected_boroughs)
    complaints_filtered = filter_by_current_week(complaints_filtered, 'created_date')
    
    if complaints_filtered.empty:
        st.warning("No data available for the selected filters.")
        return
    
    # Complaint type filter
    complaint_types = []
    if 'complaint_type' in complaints_filtered.columns:
        complaint_types = complaints_filtered['complaint_type'].unique().tolist()
    elif 'descriptor' in complaints_filtered.columns:
        complaint_types = complaints_filtered['descriptor'].unique().tolist()
    
    selected_types = st.multiselect("Complaint Type", options=complaint_types, default=[])
    
    if selected_types:
        if 'complaint_type' in complaints_filtered.columns:
            complaints_filtered = complaints_filtered[complaints_filtered['complaint_type'].isin(selected_types)]
        elif 'descriptor' in complaints_filtered.columns:
            complaints_filtered = complaints_filtered[complaints_filtered['descriptor'].isin(selected_types)]
    
    # KPI Cards - Current Week
    col1, col2, col3 = st.columns(3)
    
    with col1:
        total_complaints = len(complaints_filtered)
        st.metric("Current Week Complaints", f"{total_complaints:,}")
    
    with col2:
        if 'complaint_type' in complaints_filtered.columns:
            top_type = complaints_filtered['complaint_type'].value_counts().index[0] if not complaints_filtered.empty else "N/A"
        elif 'descriptor' in complaints_filtered.columns:
            top_type = complaints_filtered['descriptor'].value_counts().index[0] if not complaints_filtered.empty else "N/A"
        else:
            top_type = "N/A"
        st.metric("Top Complaint Type", top_type[:30])
    
    with col3:
        if not complaints_filtered.empty and 'created_date' in complaints_filtered.columns:
            complaints_dates = pd.to_datetime(complaints_filtered['created_date'], errors='coerce').dropna()
            if not complaints_dates.empty:
                days = (complaints_dates.max() - complaints_dates.min()).days + 1
                avg_daily = total_complaints / days if days > 0 else 0
                st.metric("Avg Daily Complaints", f"{avg_daily:.1f}")
            else:
                st.metric("Avg Daily Complaints", "N/A")
        else:
            st.metric("Avg Daily Complaints", "N/A")
    
    st.markdown("---")
    
    # Charts with improved styling
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("311 Complaints Over Time")
        if 'created_date' in complaints_filtered.columns:
            complaints_chart = complaints_filtered.copy()
            complaints_chart['date'] = pd.to_datetime(complaints_chart['created_date'], errors='coerce')
            complaints_chart = complaints_chart.dropna(subset=['date'])
            if not complaints_chart.empty:
                complaints_timeseries = complaints_chart.groupby(complaints_chart['date'].dt.date).size().reset_index(name='count')
                complaints_timeseries['date'] = pd.to_datetime(complaints_timeseries['date'])
                
                fig = px.line(complaints_timeseries, x='date', y='count',
                             title="Daily 311 Complaints",
                             labels={'date': 'Date', 'count': 'Number of Complaints'})
                fig.update_traces(line=dict(width=2.5, color='#4ECDC4'))
                fig.update_layout(
                    template='plotly_white',
                    height=350,
                    showlegend=False,
                    xaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
                    yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
                    title=dict(font=dict(size=14)),
                    margin=dict(l=50, r=20, t=50, b=50)
                )
                st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Complaints by Borough")
        if 'borough' in complaints_filtered.columns:
            borough_counts = complaints_filtered['borough'].value_counts().reset_index()
            borough_counts.columns = ['Borough', 'Count']
            
            fig = px.bar(borough_counts, x='Borough', y='Count',
                        title="311 Complaints by Borough",
                        labels={'Borough': 'Borough', 'Count': 'Number of Complaints'})
            fig.update_traces(marker_color='#4ECDC4', marker_line_color='#2c3e50', marker_line_width=1)
            fig.update_layout(
                template='plotly_white',
                height=350,
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
                title=dict(font=dict(size=14)),
                margin=dict(l=50, r=20, t=50, b=50)
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Top complaint types
    st.subheader("Top 10 Complaint Types")
    complaint_col = 'complaint_type' if 'complaint_type' in complaints_filtered.columns else 'descriptor'
    if complaint_col in complaints_filtered.columns:
        type_counts = complaints_filtered[complaint_col].value_counts().head(10).reset_index()
        type_counts.columns = ['Complaint Type', 'Count']
        
        fig = px.bar(type_counts, x='Count', y='Complaint Type', orientation='h',
                    title="Top 10 Complaint Types",
                    labels={'Count': 'Number of Complaints', 'Complaint Type': 'Complaint Type'})
        fig.update_traces(marker_color='#45B7D1', marker_line_color='#2c3e50', marker_line_width=1)
        fig.update_layout(
            template='plotly_white',
            height=450,
            xaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
            yaxis=dict(showgrid=False),
            title=dict(font=dict(size=14)),
            margin=dict(l=200, r=50, t=50, b=50)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Map
    st.subheader("311 Complaint Locations")
    map_data = _prepare_map_data(complaints_filtered)
    if not map_data.empty:
        st.map(map_data)
    else:
        st.info("No location data available for the selected filters.")
    
    # Data source note
    st.markdown("---")
    st.markdown("""
    <div style='background-color: #f0f2f6; padding: 15px; border-radius: 5px; margin-top: 20px;'>
    <p style='margin: 0; font-size: 0.9em; color: #666;'>
    <strong>Data Source:</strong> 311 Service Requests from 
    <a href='https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9' target='_blank'>NYC Open Data</a>. 
    Data is cached for 1 hour and may have processing delays. Geographic coordinates may be approximate.
    </p>
    </div>
    """, unsafe_allow_html=True)
