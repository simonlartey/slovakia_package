# WorldExplorer Slovakia

WorldExplorer Slovakia is a Python travel recommendation package for planning a trip to Slovakia. The project collects data from scraped tourism websites and public APIs, builds a traveller profile, recommends destinations, creates an attractions map, analyzes seasonal travel conditions, and exports dashboard-ready CSV files.

## Project Features

This package includes the five main required functions:

- `traveller_profile()` — collects a traveller's budget, travel period, travel length, interests, travel company, and mobility preference.
- `match_destinations(profile)` — matches the traveller profile to the best Slovak destinations using a transparent 0–100 scoring system.
- `attractions_map(profile=None, region=None)` — creates an interactive Folium map with attraction markers, popups, category colors, and a popularity heatmap.
- `seasonal_analysis(region, profile=None)` — analyzes monthly weather, popularity, holidays/events, and travelability for a selected region.
- `country_dashboard_data(profile=None)` — exports dashboard-ready summary CSV files for Node-RED.

## Data Sources

### Scraped Websites

The scraper collects tourism text from multiple websites and saves the results to `data/scraped_pages.csv`.

Current scraped sources include:

- Slovakia.travel
- Visit Bratislava
- 10Adventures
- Visit Liptov
- Tatry Region
- Slovakia.com

The scraper uses a custom user-agent, checks `robots.txt`, and waits between requests.

### APIs

The project uses three public APIs:

- REST Countries API — country information such as capital, population, area, currency, and official name.
- Open-Meteo Archive API — historical weather data for Slovak regions.
- Nager.Date API — Slovak public holiday data used as seasonal event information.

## Project Structure

```text
├── LICENSE
├── README.md
├── WorldExplorer
│   ├── __init__.py
│   ├── __pycache__
│   │   ├── __init__.cpython-311.pyc
│   │   ├── __init__.cpython-313.pyc
│   │   ├── apis.cpython-311.pyc
│   │   ├── apis.cpython-313.pyc
│   │   ├── config.cpython-311.pyc
│   │   ├── config.cpython-313.pyc
│   │   ├── dashboard_data.cpython-311.pyc
│   │   ├── dashboard_data.cpython-313.pyc
│   │   ├── llm.cpython-311.pyc
│   │   ├── llm.cpython-313.pyc
│   │   ├── maps.cpython-311.pyc
│   │   ├── maps.cpython-313.pyc
│   │   ├── profile.cpython-311.pyc
│   │   ├── profile.cpython-313.pyc
│   │   ├── recommender.cpython-311.pyc
│   │   ├── recommender.cpython-313.pyc
│   │   ├── scraper.cpython-311.pyc
│   │   ├── scraper.cpython-313.pyc
│   │   ├── seasonal.cpython-311.pyc
│   │   └── seasonal.cpython-313.pyc
│   ├── apis.py
│   ├── config.py
│   ├── dashboard_data.py
│   ├── llm.py
│   ├── maps.py
│   ├── profile.py
│   ├── recommender.py
│   ├── scraper.py
│   └── seasonal.py
├── data
│   ├── attractions.csv
│   ├── attractions_map.html
│   ├── budget_summary.csv
│   ├── category_summary.csv
│   ├── country_api_data.csv
│   ├── dashboard_summary.csv
│   ├── destinations.csv
│   ├── holidays_api_data.csv
│   ├── match_results.csv
│   ├── match_scores.png
│   ├── must_sees_hidden_gems.csv
│   ├── region_review_summary.csv
│   ├── scraped_pages.csv
│   ├── seasonal_analysis.png
│   ├── seasonal_data.csv
│   ├── seasonal_popularity.csv
│   └── weather_api_data.csv
├── demo.ipynb
└── node-red
    ├── node_red_flow.json
    ├── screenshot_dashboard_attraction_insights.png
    ├── screenshot_dashboard_highlights.png
    ├── screenshot_dashboard_recommendations.png
    ├── screenshot_dashboard_travel_planning_budget.png
    └── screenshot_dashboard_travel_planning_seasonal.png

```



## Setup

Install the required Python packages:

```bash
pip install pandas matplotlib requests beautifulsoup4 folium anthropic
```

The project uses Claude for travel motivation text and seasonal tips. Set the API key before running LLM features:

```bash
export ANTHROPIC_API_KEY="your_api_key_here"
```

If the API key is missing, the project still runs using fallback text.

## How to Run

Start Python from the project root:

```bash
python3
```

### 1. Scrape tourism websites

```python
from WorldExplorer.scraper import scrape_tourism_sources

scraped = scrape_tourism_sources()
print(scraped[["source", "status", "title"]])
```

This updates:

```text
data/scraped_pages.csv
```

### 2. Collect API data

```python
from WorldExplorer.apis import collect_api_data

api_data = collect_api_data()
```

This updates:

```text
data/country_api_data.csv
data/weather_api_data.csv
data/holidays_api_data.csv
data/seasonal_data.csv
```

### 3. Create a traveller profile

```python
from WorldExplorer.profile import traveller_profile

profile = traveller_profile()
```

A sample non-interactive profile can also be used:

```python
profile = {
    "country": "Slovakia",
    "budget": "mid-range",
    "travel_period": "summer",
    "travel_days": 7,
    "interests": ["Adventure", "Nature & Wildlife"],
    "travel_company": "friend group",
    "mobility": "rent a car",
}
```

### 4. Match destinations

```python
from WorldExplorer.recommender import match_destinations

results = match_destinations(profile)
print(results)
```

This updates:

```text
data/match_results.csv
data/match_scores.png
```

### 5. Create the attractions map

```python
from WorldExplorer.maps import attractions_map

travel_map = attractions_map(profile)
```

This updates:

```text
data/attractions_map.html
```

### 6. Run seasonal analysis

```python
from WorldExplorer.seasonal import seasonal_analysis

summary = seasonal_analysis("Presov Region", profile)
print(summary)
```

This updates:

```text
data/seasonal_analysis.png
```

### 7. Export dashboard data

```python
from WorldExplorer.dashboard_data import country_dashboard_data

exports = country_dashboard_data(profile)
print(exports.keys())
```

This updates:

```text
data/category_summary.csv
data/region_review_summary.csv
data/budget_summary.csv
data/must_sees_hidden_gems.csv
data/dashboard_summary.csv
data/seasonal_popularity.csv
```

## Recommendation Scoring

`match_destinations(profile)` compares each destination with the traveller profile using separate score parts:

- interests
- season
- budget
- travel company
- mobility
- airport travel time
- accommodation cost

The final score is a weighted score from 0 to 100. The top five destinations are saved to `data/match_results.csv`, and a bar chart is saved to `data/match_scores.png`.

## Seasonal Analysis

`seasonal_analysis(region, profile=None)` uses the monthly weather data created from Open-Meteo. It calculates a travelability index using temperature, rainfall, sunshine, and popularity. It also adds event markers based on Slovak public holidays from the Nager.Date API, with simple seasonal fallback labels when no holiday is available.

## Dashboard Exports

`country_dashboard_data(profile=None)` creates CSV files for dashboard use, including:

- attractions by category
- region review and popularity summary
- budget summary
- must-see and hidden-gem attractions
- seasonal popularity by month
- data quality warnings

These exported files can be connected to Node-RED.

## Demo Notebook

The `demo.ipynb` notebook demonstrates the full workflow:

1. scrape tourism websites
2. collect API data
3. use a traveller profile
4. match destinations
5. create the map
6. run seasonal analysis
7. export dashboard data