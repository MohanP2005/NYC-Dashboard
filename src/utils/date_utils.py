"""Date utility functions."""

import pandas as pd
from datetime import datetime


def get_available_date_range(df, date_col):
    """
    Get the available date range from a DataFrame.
    
    Args:
        df: DataFrame with date data
        date_col: Name of the date column
        
    Returns:
        Tuple of (min_date, max_date) or (None, None) if no data
    """
    if df.empty or date_col not in df.columns:
        return None, None
    
    df_copy = df.copy()
    df_copy[date_col] = pd.to_datetime(df_copy[date_col], errors='coerce')
    df_copy = df_copy.dropna(subset=[date_col])
    
    if df_copy.empty:
        return None, None
    
    min_date = df_copy[date_col].min().date()
    max_date = df_copy[date_col].max().date()
    
    return min_date, max_date


def get_combined_date_range(*date_ranges):
    """
    Get the combined date range from multiple date ranges.
    
    Args:
        *date_ranges: Variable number of (min_date, max_date) tuples
        
    Returns:
        Tuple of (overall_min_date, overall_max_date)
    """
    valid_ranges = [r for r in date_ranges if r[0] is not None and r[1] is not None]
    
    if not valid_ranges:
        return datetime(2010, 1, 1).date(), datetime.now().date()
    
    min_dates = [r[0] for r in valid_ranges]
    max_dates = [r[1] for r in valid_ranges]
    
    overall_min = min(min_dates)
    overall_max = max(max_dates)
    
    return overall_min, overall_max

