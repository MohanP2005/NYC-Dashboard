"""Motor vehicle collision data ingestion module."""

import streamlit as st
import pandas as pd
import requests


@st.cache_data(ttl=3600)
def load_collision_data(limit=100000):
    """
    Load motor vehicle collision data from NYC Open Data.
    
    Dataset: Motor Vehicle Collisions
    Source: https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95
    
    Args:
        limit: Maximum number of records to fetch
        
    Returns:
        DataFrame with collision data
    """
    try:
        url = "https://data.cityofnewyork.us/resource/h9gi-nx95.json"
        params = {
            "$limit": limit,
            "$order": "crash_date DESC",
            "$where": "crash_date IS NOT NULL"
        }
        
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            return pd.DataFrame()
        
        df = pd.DataFrame(data)
        
        # Clean and standardize
        if 'crash_date' in df.columns:
            df['crash_date'] = pd.to_datetime(df['crash_date'], errors='coerce')
            df['date'] = pd.to_datetime(df['crash_date']).dt.date
        
        # Convert numeric columns
        numeric_cols = ['number_of_persons_injured', 'number_of_persons_killed', 
                       'number_of_pedestrians_injured', 'number_of_pedestrians_killed',
                       'number_of_cyclist_injured', 'number_of_cyclist_killed',
                       'number_of_motorist_injured', 'number_of_motorist_killed']
        
        for col in numeric_cols:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        # Standardize borough names if present
        if 'borough' in df.columns:
            df['borough'] = df['borough'].str.title()
        
        # Clean coordinates (but don't filter out rows without them - crashes can still be counted)
        if 'latitude' in df.columns and 'longitude' in df.columns:
            df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
            df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
        
        return df
    
    except Exception as e:
        st.warning(f"Could not load collision data: {str(e)}")
        return pd.DataFrame()

