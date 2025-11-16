"""Housing and demographics data ingestion module."""

import streamlit as st
import pandas as pd
import requests
import time


@st.cache_data(ttl=3600)
def load_housing_data(limit=10000):
    """
    Load building permit data from NYC Open Data.
    
    Dataset: DOB Permit Issuance
    Source: https://data.cityofnewyork.us/Housing-Development/DOB-Permit-Issuance/ipu4-2q9a
    
    Args:
        limit: Maximum number of records to fetch (reduced for faster loading)
        
    Returns:
        DataFrame with housing/permit data
    """
    max_retries = 3
    timeout = 60  # Increased timeout
    
    for attempt in range(max_retries):
        try:
            url = "https://data.cityofnewyork.us/resource/ipu4-2q9a.json"
            params = {
                "$limit": limit,
                "$order": "filing_date DESC",
                "$where": "filing_date IS NOT NULL"
            }
            
            response = requests.get(url, params=params, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            
            if not data:
                return pd.DataFrame()
            
            df = pd.DataFrame(data)
            
            # Clean and standardize
            if 'filing_date' in df.columns:
                df['filing_date'] = pd.to_datetime(df['filing_date'], errors='coerce')
                df['date'] = pd.to_datetime(df['filing_date']).dt.date
            
            # Standardize borough names
            if 'borough' in df.columns:
                df['borough'] = df['borough'].str.title()
            
            return df
        
        except requests.exceptions.Timeout:
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 2  # Exponential backoff: 2s, 4s, 6s
                time.sleep(wait_time)
                continue
            else:
                st.warning("Could not load housing data: Request timed out after multiple attempts. The API may be slow or unavailable.")
                return pd.DataFrame()
        
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = (attempt + 1) * 2
                time.sleep(wait_time)
                continue
            else:
                st.warning(f"Could not load housing data: {str(e)}")
                return pd.DataFrame()
    
    return pd.DataFrame()


@st.cache_data
def load_demographics_data():
    """
    Load basic demographic data by borough.
    
    Returns a simple DataFrame with borough-level demographics.
    Based on 2020 Census data approximations.
    
    Returns:
        DataFrame with borough demographics
    """
    demographics = {
        'Borough': ['Manhattan', 'Brooklyn', 'Queens', 'Bronx', 'Staten Island'],
        'Population': [1694251, 2736074, 2405464, 1472654, 495747],
        'Median_Income': [85000, 60000, 65000, 42000, 75000]  # Approximate
    }
    return pd.DataFrame(demographics)

