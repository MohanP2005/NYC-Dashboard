"""Housing & Demographics page component."""

import streamlit as st
import pandas as pd
import plotly.express as px
from ..utils.filters import filter_by_borough


def show_housing_page(housing_df, demographics_df, selected_boroughs):
    """Display housing and demographics page."""
    st.header("🏠 Housing & Demographics")
    
    # Demographics Section
    st.subheader("Demographics by Borough")
    
    if not demographics_df.empty:
        demographics_filtered = demographics_df[demographics_df['Borough'].isin(selected_boroughs)]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Population by Borough**")
            fig = px.bar(demographics_filtered, x='Borough', y='Population',
                        title="Population by Borough",
                        labels={'Borough': 'Borough', 'Population': 'Population'})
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
        
        with col2:
            st.markdown("**Median Income by Borough**")
            fig = px.bar(demographics_filtered, x='Borough', y='Median_Income',
                        title="Median Income by Borough ($)",
                        labels={'Borough': 'Borough', 'Median_Income': 'Median Income ($)'})
            fig.update_traces(marker_color='#45B7D1', marker_line_color='#2c3e50', marker_line_width=1)
            fig.update_layout(
                template='plotly_white',
                height=350,
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor='rgba(128,128,128,0.2)'),
                title=dict(font=dict(size=14)),
                margin=dict(l=50, r=20, t=50, b=50)
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Display demographics table
        st.markdown("**Demographic Summary**")
        st.dataframe(demographics_filtered, use_container_width=True, hide_index=True)
    
    # Data source note
    st.markdown("---")
    st.markdown("""
    <div style='background-color: #f0f2f6; padding: 15px; border-radius: 5px; margin-top: 20px;'>
    <p style='margin: 0; font-size: 0.9em; color: #666;'>
    <strong>Data Sources:</strong> Demographic data based on 2020 Census estimates. 
    Data may not reflect real-time changes.
    </p>
    </div>
    """, unsafe_allow_html=True)
