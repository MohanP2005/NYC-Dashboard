"""Data filtering utility functions."""

import pandas as pd
from datetime import datetime, timedelta


def filter_by_date_range(df, date_col, start_date, end_date):
    """
    Filter DataFrame by date range.
    
    Args:
        df: DataFrame to filter
        date_col: Name of the date column
        start_date: Start date (inclusive)
        end_date: End date (inclusive)
        
    Returns:
        Filtered DataFrame
    """
    if df.empty or date_col not in df.columns:
        return df
    
    df_filtered = df.copy()
    df_filtered[date_col] = pd.to_datetime(df_filtered[date_col], errors='coerce')
    
    # Normalize dates to just the date part (remove time component) for comparison
    df_filtered['_date_only'] = df_filtered[date_col].dt.normalize().dt.date
    
    # Convert start_date and end_date to date objects if they aren't already
    if isinstance(start_date, pd.Timestamp):
        start_date = start_date.date()
    if isinstance(end_date, pd.Timestamp):
        end_date = end_date.date()
    
    # Filter: include all records where the date is between start and end (inclusive)
    mask = (df_filtered['_date_only'] >= start_date) & (df_filtered['_date_only'] <= end_date)
    result = df_filtered[mask].drop(columns=['_date_only'], errors='ignore')
    return result


def filter_by_borough(df, borough_col, selected_boroughs):
    """
    Filter DataFrame by selected boroughs.
    
    Args:
        df: DataFrame to filter
        borough_col: Name of the borough column
        selected_boroughs: List of borough names to include
        
    Returns:
        Filtered DataFrame
    """
    if df.empty or borough_col not in df.columns or not selected_boroughs:
        return df
    
    return df[df[borough_col].isin(selected_boroughs)]


def get_current_week_range():
    """
    Get the start (Monday) and end (Sunday) dates of the current week.
    
    Returns:
        tuple: (start_date, end_date) as date objects
    """
    today = datetime.now().date()
    # Get Monday of current week (0 = Monday, 6 = Sunday)
    days_since_monday = today.weekday()
    start_date = today - timedelta(days=days_since_monday)
    end_date = start_date + timedelta(days=6)  # Sunday
    return start_date, end_date


def filter_by_current_week(df, date_col):
    """
    Filter DataFrame to only include records from the current week (Monday-Sunday).
    If current week has no data, falls back to the most recent week with data.
    """
    if df.empty or date_col not in df.columns:
        return df
    
    start_date, end_date = get_current_week_range()
    filtered = filter_by_date_range(df, date_col, start_date, end_date)
    
    # If no data for current week, try to find the most recent week with data
    if filtered.empty:
        df_copy = df.copy()
        df_copy[date_col] = pd.to_datetime(df_copy[date_col], errors='coerce')
        df_copy = df_copy.dropna(subset=[date_col])
        
        if not df_copy.empty:
            # Get the most recent date in the dataset
            most_recent_date = df_copy[date_col].max().date()
            # Calculate the week that contains this date
            days_since_monday = most_recent_date.weekday()
            week_start = most_recent_date - timedelta(days=days_since_monday)
            week_end = week_start + timedelta(days=6)
            # Filter to that week
            filtered = filter_by_date_range(df, date_col, week_start, week_end)
    
    return filtered

