import pandas as pd
import matplotlib.pyplot as plt

from WorldExplorer.config import SEASONAL_DATA_CSV, SEASONAL_ANALYSIS_PNG
from WorldExplorer.llm import seasonal_tips


def load_seasonal_data():
    return pd.read_csv(SEASONAL_DATA_CSV)


def calculate_travelability(row):
    temperature = row["temperature_c"]
    rainfall = row["rainfall_mm"]
    sunshine = row["sunshine_hours"]
    popularity = row["popularity"]

    temperature_score = max(0, 100 - abs(20 - temperature) * 4)
    rainfall_score = max(0, 100 - rainfall)
    sunshine_score = min(100, sunshine * 10)
    popularity_score = popularity

    return round(
        temperature_score * 0.35
        + rainfall_score * 0.25
        + sunshine_score * 0.25
        + popularity_score * 0.15,
        2,
    )


def get_profile_ideal_months(profile):
    if profile is None:
        return []

    interests = profile.get("interests", [])
    period = profile.get("travel_period")

    ideal_months = set()

    if period:
        ideal_months.add(period)

    if "Adventure" in interests or "Nature & Wildlife" in interests:
        ideal_months.update(["june", "july", "august", "september"])

    if "Culture & History" in interests or "Citytrip" in interests:
        ideal_months.update(["april", "may", "september", "october", "december"])

    if "Wellness & Spa" in interests:
        ideal_months.update(["january", "february", "march", "october", "november", "december"])

    if "Gastronomy" in interests:
        ideal_months.update(["may", "june", "september", "october"])

    if "Sun & Sea" in interests:
        ideal_months.update(["june", "july", "august"])

    if "Backpacker/Budget" in interests:
        ideal_months.update(["march", "april", "may", "september", "october"])

    return list(ideal_months)


def generate_seasonal_tips(region, best_months, profile=None):
    return seasonal_tips(region, best_months, profile)


def seasonal_analysis(region, profile=None):
    data = load_seasonal_data()
    region_data = data[data["region"].str.lower() == region.lower()].copy()

    if region_data.empty:
        print(f"No seasonal data found for region: {region}")
        return None

    region_data["travelability_index"] = region_data.apply(calculate_travelability, axis=1)

    month_order = [
        "january", "february", "march", "april", "may", "june",
        "july", "august", "september", "october", "november", "december",
    ]

    region_data["month"] = pd.Categorical(
        region_data["month"],
        categories=month_order,
        ordered=True,
    )
    region_data = region_data.sort_values("month")

    best_months = (
        region_data.sort_values("travelability_index", ascending=False)
        .head(3)["month"]
        .astype(str)
        .tolist()
    )

    profile_ideal_months = get_profile_ideal_months(profile)

    plt.figure(figsize=(13, 7))

    plt.plot(
        region_data["month"],
        region_data["temperature_c"],
        marker="o",
        label="Temperature (°C)",
    )

    plt.plot(
        region_data["month"],
        region_data["rainfall_mm"],
        marker="o",
        label="Rainfall (mm)",
    )

    plt.plot(
        region_data["month"],
        region_data["sunshine_hours"],
        marker="o",
        label="Sunshine hours",
    )

    plt.plot(
        region_data["month"],
        region_data["travelability_index"],
        marker="o",
        linewidth=3,
        label="Travelability index",
    )

    for _, row in region_data.iterrows():
        month = str(row["month"])

        if month in profile_ideal_months:
            plt.axvline(month, linestyle="--", alpha=0.18)

    event_months = region_data[
        region_data["event"].notna() & (region_data["event"].astype(str).str.strip() != "")
    ]

    plt.scatter(
        event_months["month"],
        event_months["travelability_index"],
        marker="*",
        s=120,
        label="Event month",
    )

    plt.title(f"Seasonal Travel Analysis: {region}", pad=20)
    plt.xlabel("Month")
    plt.ylabel("Value")
    plt.xticks(rotation=35)
    plt.ylim(0, 105)
    plt.legend(loc="upper left", bbox_to_anchor=(1.02, 1))
    plt.tight_layout()
    plt.savefig(SEASONAL_ANALYSIS_PNG, bbox_inches="tight")
    plt.close()

    tips = generate_seasonal_tips(region, best_months, profile)

    events = (
        region_data[["month", "event"]]
        .dropna()
        .query("event != ''")
        .to_dict(orient="records")
    )

    summary = {
        "region": region,
        "best_months": best_months,
        "seasonal_tips": tips,
        "events": events,
        "chart_path": str(SEASONAL_ANALYSIS_PNG),
    }

    return summary