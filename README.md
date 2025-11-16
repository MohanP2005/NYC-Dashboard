# 🗽 NYC Public Data Dashboard

A comprehensive Streamlit dashboard for exploring New York City public data including crime statistics, 311 quality of life complaints, transportation metrics, and housing demographics.

## Features

- **Multi-Page Dashboard**: Navigate between Overview, Crime & Public Safety, 311 Quality of Life, Transportation, and Housing & Demographics
- **Interactive Visualizations**: Explore data with interactive charts, maps, and bar charts
- **Real-Time Data**: Fetches live data from NYC Open Data and MTA APIs
- **Current Week Analytics**: All metrics show current week totals (Monday-Sunday) for up-to-date insights
- **Borough Filtering**: Filter data by borough (Manhattan, Brooklyn, Queens, Bronx, Staten Island)
- **Performance Optimized**: Uses Streamlit caching and data sampling for fast loading
- **Automatic Fallback**: If current week has no data, automatically shows most recent week with data

## Data Sources

- **NYPD Complaint Data**: [NYC Open Data](https://data.cityofnewyork.us/Public-Safety/NYPD-Complaint-Data-Historic/qgea-i56i)
- **311 Service Requests**: [NYC Open Data](https://data.cityofnewyork.us/Social-Services/311-Service-Requests-from-2010-to-Present/erm2-nwe9)
- **MTA Subway Ridership**: [NY State Open Data](https://data.ny.gov/Transportation/MTA-Subway-Hourly-Ridership-Beginning-February-202/wujg-7c2s)
- **Motor Vehicle Collisions**: [NYC Open Data](https://data.cityofnewyork.us/Public-Safety/Motor-Vehicle-Collisions-Crashes/h9gi-nx95)
- **Demographics**: Based on 2020 Census estimates

## Installation

1. Navigate to the project directory:
```bash
cd "NYC Dashboard"
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the Streamlit app:
```bash
streamlit run dashboard/app.py
```

The app will open in your browser at `http://localhost:8501`

## Dashboard Pages

### 1. Overview
- Current week KPIs across all domains (Crimes, 311 Complaints, Ridership, Crashes, Fatalities)
- Data availability diagnostics showing date ranges and record counts
- Crime hotspots map
- All metrics show current week totals (Monday-Sunday)

### 2. Crime & Public Safety
- Current week crimes, average crimes per day, top offenses, shooting incidents
- Crimes by borough (bar chart)
- Crimes by offense type (top 10)
- Interactive crime location map
- Download filtered crime data

### 3. 311 Quality of Life
- Current week complaints and top complaint types
- Daily complaints trend
- Complaints by borough
- Interactive map of complaint locations
- Filter by complaint type

### 4. Transportation
- Top stations by ridership (current week)
- Current week motor vehicle collision statistics
- Crashes per day by day of week (bar chart)
- Crashes by borough
- Crash locations map
- Filter by crash severity (all/injuries/fatalities)

### 5. Housing & Demographics
- Population and median income by borough
- Demographic summary table

## Global Filters

The sidebar includes global filters that apply across pages:
- **Borough**: Multi-select filter for Manhattan, Brooklyn, Queens, Bronx, Staten Island
- **Current Week Focus**: All pages automatically show current week (Monday-Sunday) data

## Performance Notes

- Data is cached for 1 hour to improve performance
- Large datasets are sampled for map visualizations (max 1000-2000 points)
- Default data limits are set to balance completeness and performance (100k records for most datasets)
- Automatic retry logic with exponential backoff for API timeouts

## Limitations

- Data may have processing delays (some datasets update daily/weekly)
- Geographic coordinates may be approximate
- Some historical data may be incomplete
- Map visualizations use sampling for large datasets
- Current week data may be incomplete if it's early in the week or data hasn't been updated yet
- If current week has no data, the app automatically falls back to the most recent week with data

## Project Structure

```
NYC Dashboard/
├── dashboard/
│   └── app.py              # Main Streamlit application
├── src/
│   ├── ingest/             # Data ingestion modules
│   │   ├── nypd.py         # NYPD complaint data
│   │   ├── service_311.py  # 311 service requests
│   │   ├── mta.py          # MTA ridership data
│   │   ├── collisions.py   # Vehicle collision data
│   │   └── housing.py      # Housing and demographics
│   ├── pages/              # Page components
│   │   ├── overview.py     # Overview page
│   │   ├── crime.py        # Crime & Public Safety page
│   │   ├── service_311.py  # 311 Quality of Life page
│   │   ├── transportation.py  # Transportation page
│   │   └── housing.py      # Housing & Demographics page
│   └── utils/              # Utility functions
│       └── filters.py      # Data filtering utilities
├── data/                   # Data storage (auto-generated)
│   ├── cache/              # Cached API responses
│   ├── processed/          # Processed datasets
│   └── raw/                # Raw data files
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Deployment

This app is ready for deployment on Streamlit Community Cloud:

1. Push this repository to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account
4. Select this repository
5. Set main file path to: `dashboard/app.py`
6. Deploy!

## Technologies

- **Python 3.8+**
- **Streamlit**: Web framework
- **Pandas**: Data manipulation
- **Plotly**: Interactive visualizations
- **Requests**: API data fetching

## License

MIT License

## Author

Mohan Panwar

