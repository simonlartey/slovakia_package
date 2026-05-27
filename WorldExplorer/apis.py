import requests
import pandas as pd

from WorldExplorer.config import (
    COUNTRY_CODE,
    COUNTRY_NAME,
    COUNTRY_API_DATA_CSV,
    HOLIDAYS_API_DATA_CSV,
    WEATHER_API_DATA_CSV,
    SEASONAL_DATA_CSV,
    SLOVAK_REGIONS,
)


def fetch_country_info():
    url = "https://restcountries.com/v3.1/name/slovakia"

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    data = response.json()[0]

    country_info = {
        "country": COUNTRY_NAME,
        "capital": data.get("capital", [""])[0],
        "region": data.get("region", ""),
        "subregion": data.get("subregion", ""),
        "population": data.get("population", 0),
        "area": data.get("area", 0),
        "currency": list(data.get("currencies", {}).keys())[0],
        "official_name": data.get("name", {}).get("official", ""),
    }

    country_df = pd.DataFrame([country_info])
    country_df.to_csv(COUNTRY_API_DATA_CSV, index=False)

    print(f"Country API data saved to {COUNTRY_API_DATA_CSV}")
    return country_df


def fetch_historical_weather_for_region(region):
    url = "https://archive-api.open-meteo.com/v1/archive"

    params = {
        "latitude": region["latitude"],
        "longitude": region["longitude"],
        "start_date": "2024-01-01",
        "end_date": "2024-12-31",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum,sunshine_duration",
        "timezone": "Europe/Bratislava",
    }

    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()

    data = response.json()
    daily = data["daily"]

    rows = []

    for index, date in enumerate(daily["time"]):
        rows.append(
            {
                "region": region["name"],
                "date": date,
                "temperature_max_c": daily["temperature_2m_max"][index],
                "temperature_min_c": daily["temperature_2m_min"][index],
                "precipitation_mm": daily["precipitation_sum"][index],
                "sunshine_seconds": daily["sunshine_duration"][index],
            }
        )

    return rows


def fetch_weather_data():
    all_rows = []

    for region in SLOVAK_REGIONS:
        try:
            rows = fetch_historical_weather_for_region(region)
            all_rows.extend(rows)
            print(f"Historical weather data collected for {region['name']}")
        except Exception as error:
            print(f"Could not collect weather for {region['name']}: {error}")

    weather_df = pd.DataFrame(all_rows)
    weather_df.to_csv(WEATHER_API_DATA_CSV, index=False)

    print(f"Weather API data saved to {WEATHER_API_DATA_CSV}")
    return weather_df


def fetch_holiday_data(year=2024):
    """Fetch public holidays for Slovakia from the Nager.Date API."""
    url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{COUNTRY_CODE}"

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    holidays = response.json()
    rows = []

    for holiday in holidays:
        rows.append(
            {
                "date": holiday.get("date", ""),
                "local_name": holiday.get("localName", ""),
                "name": holiday.get("name", ""),
                "country_code": holiday.get("countryCode", COUNTRY_CODE),
            }
        )

    holidays_df = pd.DataFrame(rows)
    holidays_df.to_csv(HOLIDAYS_API_DATA_CSV, index=False)

    print(f"Holiday API data saved to {HOLIDAYS_API_DATA_CSV}")
    return holidays_df


def join_first_three(names):
    selected_names = list(names.head(3))
    return "; ".join(selected_names)


def get_month_name(date_value):
    return pd.to_datetime(date_value).strftime("%B").lower()


def estimate_popularity(month):
    high_season = ["june", "july", "august", "december"]
    shoulder_season = ["april", "may", "september", "october"]

    if month in high_season:
        return 85
    if month in shoulder_season:
        return 70
    return 50


def estimate_event(month):
    events = {
        "january": "Winter and ski season",
        "february": "Winter and ski season",
        "march": "Early spring travel season",
        "april": "Spring travel season",
        "may": "Spring cultural events",
        "june": "Summer festivals",
        "july": "Peak summer travel season",
        "august": "Peak summer travel season",
        "september": "Wine and cultural events",
        "october": "Autumn travel season",
        "november": "Quiet low season",
        "december": "Christmas markets and winter season",
    }

    return events.get(month, "")


def build_seasonal_data_from_weather(weather_df, holidays_df=None):
    weather = weather_df.copy()

    weather["month"] = weather["date"].apply(get_month_name)
    weather["temperature_c"] = (
        (weather["temperature_max_c"] + weather["temperature_min_c"]) / 2
    ).round(1)

    weather["rainfall_mm"] = weather["precipitation_mm"]
    weather["sunshine_hours"] = (weather["sunshine_seconds"] / 3600).round(1)

    seasonal = (
        weather.groupby(["region", "month"])
        .agg(
            temperature_c=("temperature_c", "mean"),
            rainfall_mm=("rainfall_mm", "mean"),
            sunshine_hours=("sunshine_hours", "mean"),
        )
        .reset_index()
    )

    seasonal["temperature_c"] = seasonal["temperature_c"].round(1)
    seasonal["rainfall_mm"] = seasonal["rainfall_mm"].round(1)
    seasonal["sunshine_hours"] = seasonal["sunshine_hours"].round(1)
    seasonal["popularity"] = seasonal["month"].apply(estimate_popularity)
    seasonal["event"] = seasonal["month"].apply(estimate_event)

    if holidays_df is not None and not holidays_df.empty:
        holidays = holidays_df.copy()
        holidays["month"] = holidays["date"].apply(get_month_name)

        holiday_events = (
            holidays.groupby("month")["local_name"]
            .apply(join_first_three)
            .reset_index()
        )

        holiday_events = holiday_events.rename(columns={"local_name": "holiday_event"})

        seasonal = seasonal.merge(
            holiday_events,
            on="month",
            how="left",
        )

        seasonal["event"] = seasonal["holiday_event"].fillna(seasonal["event"])
        seasonal = seasonal.drop(columns=["holiday_event"])

    month_order = [
        "january", "february", "march", "april", "may", "june",
        "july", "august", "september", "october", "november", "december",
    ]

    seasonal["month"] = pd.Categorical(
        seasonal["month"],
        categories=month_order,
        ordered=True,
    )

    seasonal = seasonal.sort_values(["region", "month"])
    seasonal["month"] = seasonal["month"].astype(str)

    seasonal.to_csv(SEASONAL_DATA_CSV, index=False)

    print(f"Seasonal data saved to {SEASONAL_DATA_CSV}")
    return seasonal


def collect_api_data():
    country_df = fetch_country_info()
    weather_df = fetch_weather_data()
    holidays_df = fetch_holiday_data()
    seasonal_df = build_seasonal_data_from_weather(weather_df, holidays_df)

    return {
        "country": country_df,
        "weather": weather_df,
        "holidays": holidays_df,
        "seasonal": seasonal_df,
    }