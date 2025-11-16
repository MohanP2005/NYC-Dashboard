"""NYPD complaint data ingestion module."""

import streamlit as st
import pandas as pd
import requests


@st.cache_data(ttl=3600)  # Cache for 1 hour
def load_nypd_complaint_data(limit=100000):
    """
    Load NYPD complaint data from NYC Open Data.
    
    Dataset: NYPD Complaint Data (Historic)
    Source: https://data.cityofnewyork.us/Public-Safety/NYPD-Complaint-Data-Historic/qgea-i56i
    
    Args:
        limit: Maximum number of records to fetch (increased to get more historical data)
        
    Returns:
        DataFrame with crime complaint data
    """
    try:
        # Using NYC Open Data Socrata API
        # Fetch more recent data to cover a wider date range
        url = "https://data.cityofnewyork.us/resource/qgea-i56i.json"
        params = {
            "$limit": limit,
            "$order": "cmplnt_fr_dt DESC",
            "$where": "cmplnt_fr_dt IS NOT NULL"
        }
        
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if not data:
            return pd.DataFrame()
        
        df = pd.DataFrame(data)
        
        # Clean and standardize columns
        if 'cmplnt_fr_dt' in df.columns:
            df['cmplnt_fr_dt'] = pd.to_datetime(df['cmplnt_fr_dt'], errors='coerce')
        if 'cmplnt_fr_tm' in df.columns:
            df['cmplnt_fr_tm'] = pd.to_datetime(df['cmplnt_fr_tm'], format='%H:%M:%S', errors='coerce').dt.time
        
        # Standardize borough names
        if 'boro_nm' in df.columns:
            df['boro_nm'] = df['boro_nm'].str.title()
            df['boro_nm'] = df['boro_nm'].replace({
                'Manhattan': 'Manhattan',
                'Brooklyn': 'Brooklyn',
                'Queens': 'Queens',
                'Bronx': 'Bronx',
                'Staten Island': 'Staten Island'
            })
        
        # Extract hour and day of week
        if 'cmplnt_fr_dt' in df.columns:
            df['hour'] = pd.to_datetime(df['cmplnt_fr_dt']).dt.hour
            df['day_of_week'] = pd.to_datetime(df['cmplnt_fr_dt']).dt.day_name()
            df['date'] = pd.to_datetime(df['cmplnt_fr_dt']).dt.date
        
        # Ensure latitude and longitude are numeric
        if 'latitude' in df.columns:
            df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
        if 'longitude' in df.columns:
            df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
        
        return df
    
    except Exception as e:
        st.warning(f"Could not load NYPD data: {str(e)}")
        return pd.DataFrame()

