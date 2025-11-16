"""311 service request data ingestion module."""

import streamlit as st
import pandas as pd
import requests


@st.cache_data(ttl=3600)
def load_311_data(limit=100000):
    """
    Load 311 service request data from NYC Open Data.
    
    Dataset: 311 Service Requests
    Source: https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9
    
    Args:
        limit: Maximum number of records to fetch (increased to get more historical data)
        
    Returns:
        DataFrame with 311 complaint data
    """
    try:
        url = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
        params = {
            "$limit": limit,
            "$order": "created_date DESC",
            "$where": "created_date IS NOT NULL"
        }
        
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            return pd.DataFrame()
        
        df = pd.DataFrame(data)
        
        # Clean and standardize
        if 'created_date' in df.columns:
            df['created_date'] = pd.to_datetime(df['created_date'], errors='coerce')
            df['date'] = pd.to_datetime(df['created_date']).dt.date
        
        # Standardize borough names
        if 'borough' in df.columns:
            df['borough'] = df['borough'].str.title()
        
        # Clean coordinates (but don't filter out rows without them - we still want the data)
        if 'latitude' in df.columns and 'longitude' in df.columns:
            df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
            df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
        
        return df
    
    except Exception as e:
        st.warning(f"Could not load 311 data: {str(e)}")
        return pd.DataFrame()

