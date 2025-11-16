"""MTA subway ridership data ingestion module."""

import streamlit as st
import pandas as pd
import requests


@st.cache_data(ttl=3600)
def load_mta_ridership_data(limit=100000):
    """
    Load MTA subway ridership data.
    
    Dataset: MTA Subway Hourly Ridership
    Source: https://data.ny.gov/Transportation/MTA-Subway-Hourly-Ridership-Beginning-February-202/wujg-7c2s
    
    Args:
        limit: Maximum number of records to fetch
        
    Returns:
        DataFrame with subway ridership data
    """
    try:
        url = "https://data.ny.gov/resource/wujg-7c2s.json"
        params = {
            "$limit": limit,
            "$order": "transit_timestamp DESC"
        }
        
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            return pd.DataFrame()
        
        df = pd.DataFrame(data)
        
        # Clean and standardize
        if 'transit_timestamp' in df.columns:
            df['transit_timestamp'] = pd.to_datetime(df['transit_timestamp'], errors='coerce')
            df['date'] = pd.to_datetime(df['transit_timestamp']).dt.date
        
        # Convert ridership to numeric
        if 'ridership' in df.columns:
            df['ridership'] = pd.to_numeric(df['ridership'], errors='coerce')
        
        return df
    
    except Exception as e:
        st.warning(f"Could not load MTA data: {str(e)}")
        return pd.DataFrame()

