"""Data ingestion modules for NYC Open Data sources."""

from .nypd import load_nypd_complaint_data
from .service_311 import load_311_data
from .mta import load_mta_ridership_data
from .collisions import load_collision_data
from .housing import load_housing_data, load_demographics_data

__all__ = [
    'load_nypd_complaint_data',
    'load_311_data',
    'load_mta_ridership_data',
    'load_collision_data',
    'load_housing_data',
    'load_demographics_data',
]

