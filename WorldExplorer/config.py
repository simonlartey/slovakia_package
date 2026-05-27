"""
Configuration values for the WorldExplorer Slovakia package.

This file keeps country-specific settings, traveller profile options,
category names, and data paths in one place.
"""

from pathlib import Path

# Base paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

# Country configuration
COUNTRY_NAME = "Slovakia"
COUNTRY_CODE = "SK"
DEFAULT_CURRENCY = "EUR"

SLOVAK_REGIONS = [
    {"name": "Bratislava Region", "latitude": 48.1486, "longitude": 17.1077},
    {"name": "Presov Region", "latitude": 49.1413, "longitude": 20.2208},
    {"name": "Kosice Region", "latitude": 48.7208, "longitude": 21.2578},
    {"name": "Banska Bystrica Region", "latitude": 48.7363, "longitude": 19.1462},
    {"name": "Zilina Region", "latitude": 49.2231, "longitude": 18.7394},
    {"name": "Trnava Region", "latitude": 48.3774, "longitude": 17.5872},
]

# Traveller profile options
BUDGET_OPTIONS = ["backpacker", "mid-range", "luxury"]

TRAVEL_PERIOD_OPTIONS = [
    "spring",
    "summer",
    "autumn",
    "winter",
    "january",
    "february",
    "march",
    "april",
    "may",
    "june",
    "july",
    "august",
    "september",
    "october",
    "november",
    "december",
]

INTEREST_OPTIONS = [
    "Sun & Sea",
    "Adventure",
    "Culture & History",
    "Nature & Wildlife",
    "Citytrip",
    "Gastronomy",
    "Wellness & Spa",
    "Backpacker/Budget",
]

TRAVEL_COMPANY_OPTIONS = [
    "solo",
    "couple",
    "family with kids",
    "friend group",
]

MOBILITY_OPTIONS = [
    "rent a car",
    "public transport",
    "cycle",
]

# Map colors for attraction categories
CATEGORY_COLORS = {
    "Sun & Sea": "blue",
    "Adventure": "red",
    "Culture & History": "purple",
    "Nature & Wildlife": "green",
    "Citytrip": "orange",
    "Gastronomy": "darkred",
    "Wellness & Spa": "pink",
    "Backpacker/Budget": "gray",
}

# Output files
DESTINATIONS_CSV = DATA_DIR / "destinations.csv"
ATTRACTIONS_CSV = DATA_DIR / "attractions.csv"
MATCH_RESULTS_CSV = DATA_DIR / "match_results.csv"
DASHBOARD_SUMMARY_CSV = DATA_DIR / "dashboard_summary.csv"
CATEGORY_SUMMARY_CSV = DATA_DIR / "category_summary.csv"
BUDGET_SUMMARY_CSV = DATA_DIR / "budget_summary.csv"
REGION_REVIEW_SUMMARY_CSV = DATA_DIR / "region_review_summary.csv"
MUST_SEES_HIDDEN_GEMS_CSV = DATA_DIR / "must_sees_hidden_gems.csv"
SEASONAL_DATA_CSV = DATA_DIR / "seasonal_data.csv"
SEASONAL_POPULARITY_CSV = DATA_DIR / "seasonal_popularity.csv"
SCRAPED_PAGES_CSV = DATA_DIR / "scraped_pages.csv"
COUNTRY_API_DATA_CSV = DATA_DIR / "country_api_data.csv"
WEATHER_API_DATA_CSV = DATA_DIR / "weather_api_data.csv"
HOLIDAYS_API_DATA_CSV = DATA_DIR / "holidays_api_data.csv"
ATTRACTIONS_MAP_HTML = DATA_DIR / "attractions_map.html"
MATCH_SCORES_PNG = DATA_DIR / "match_scores.png"
SEASONAL_ANALYSIS_PNG = DATA_DIR / "seasonal_analysis.png"