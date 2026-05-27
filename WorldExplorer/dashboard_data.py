import pandas as pd

from WorldExplorer.config import (
    ATTRACTIONS_CSV,
    DESTINATIONS_CSV,
    SEASONAL_DATA_CSV,
    CATEGORY_SUMMARY_CSV,
    REGION_REVIEW_SUMMARY_CSV,
    BUDGET_SUMMARY_CSV,
    MUST_SEES_HIDDEN_GEMS_CSV,
    DASHBOARD_SUMMARY_CSV,
    SEASONAL_POPULARITY_CSV,
)


def load_dashboard_sources():
    attractions = pd.read_csv(ATTRACTIONS_CSV)
    destinations = pd.read_csv(DESTINATIONS_CSV)
    seasonal = pd.read_csv(SEASONAL_DATA_CSV)
    return attractions, destinations, seasonal


def filter_by_profile(attractions, profile=None):
    if profile is None:
        return attractions

    interests = profile.get("interests", [])

    if not interests:
        return attractions

    return attractions[attractions["category"].isin(interests)]


def create_category_summary(attractions):
    summary = (
        attractions.groupby("category")
        .agg(
            attraction_count=("name", "count"),
            average_review=("average_review", "mean"),
            average_popularity=("popularity", "mean"),
        )
        .reset_index()
    )

    summary["average_review"] = summary["average_review"].round(2)
    summary["average_popularity"] = summary["average_popularity"].round(2)

    return summary


def create_region_review_summary(attractions):
    summary = (
        attractions.groupby("region")
        .agg(
            attraction_count=("name", "count"),
            average_review=("average_review", "mean"),
            average_popularity=("popularity", "mean"),
        )
        .reset_index()
    )

    summary["average_review"] = summary["average_review"].round(2)
    summary["average_popularity"] = summary["average_popularity"].round(2)

    return summary


def create_budget_summary(destinations):
    summary = (
        destinations.groupby("budget_level")
        .agg(
            destination_count=("name", "count"),
            average_cost_per_night=("avg_cost_per_night", "mean"),
        )
        .reset_index()
    )

    summary["average_cost_per_night"] = summary["average_cost_per_night"].round(2)

    return summary


def create_seasonal_popularity_summary(seasonal):
    summary = (
        seasonal.groupby("month")
        .agg(
            average_popularity=("popularity", "mean"),
            average_temperature_c=("temperature_c", "mean"),
            average_rainfall_mm=("rainfall_mm", "mean"),
            average_sunshine_hours=("sunshine_hours", "mean"),
        )
        .reset_index()
    )

    summary["average_popularity"] = summary["average_popularity"].round(2)
    summary["average_temperature_c"] = summary["average_temperature_c"].round(2)
    summary["average_rainfall_mm"] = summary["average_rainfall_mm"].round(2)
    summary["average_sunshine_hours"] = summary["average_sunshine_hours"].round(2)

    month_order = [
        "january", "february", "march", "april", "may", "june",
        "july", "august", "september", "october", "november", "december",
    ]

    summary["month"] = pd.Categorical(
        summary["month"],
        categories=month_order,
        ordered=True,
    )

    summary = summary.sort_values("month")
    summary["month"] = summary["month"].astype(str)

    return summary


def create_must_sees_hidden_gems(attractions):
    attractions = attractions.copy()

    attractions["fame_gap"] = attractions["average_review"] * 20 - attractions["popularity"]

    must_sees = attractions.sort_values(
        by=["popularity", "average_review"],
        ascending=False,
    ).head(5)

    hidden_gems = attractions.sort_values(
        by=["fame_gap", "average_review"],
        ascending=False,
    ).head(5)

    must_sees = must_sees.assign(type="must-see")
    hidden_gems = hidden_gems.assign(type="hidden gem")

    return pd.concat([must_sees, hidden_gems], ignore_index=True)


def quality_control(attractions, destinations):
    warnings = []

    if attractions.isna().sum().sum() > 0:
        warnings.append("Missing values found in attractions data.")

    if destinations.isna().sum().sum() > 0:
        warnings.append("Missing values found in destinations data.")

    if (attractions["average_review"] < 0).any() or (attractions["average_review"] > 5).any():
        warnings.append("Average review values outside 0-5 range found.")

    if (attractions["popularity"] < 0).any() or (attractions["popularity"] > 100).any():
        warnings.append("Popularity values outside 0-100 range found.")

    if (destinations["avg_cost_per_night"] < 0).any():
        warnings.append("Negative accommodation cost found.")

    if not warnings:
        warnings.append("No major data quality issues found.")

    return warnings


def country_dashboard_data(profile=None):
    attractions, destinations, seasonal = load_dashboard_sources()
    filtered_attractions = filter_by_profile(attractions, profile)

    category_summary = create_category_summary(filtered_attractions)
    region_summary = create_region_review_summary(filtered_attractions)
    budget_summary = create_budget_summary(destinations)
    must_sees_hidden_gems = create_must_sees_hidden_gems(filtered_attractions)
    warnings = quality_control(filtered_attractions, destinations)

    category_summary.to_csv(CATEGORY_SUMMARY_CSV, index=False)
    region_summary.to_csv(REGION_REVIEW_SUMMARY_CSV, index=False)
    budget_summary.to_csv(BUDGET_SUMMARY_CSV, index=False)
    must_sees_hidden_gems.to_csv(MUST_SEES_HIDDEN_GEMS_CSV, index=False)

    dashboard_summary = {
        "total_attractions": len(filtered_attractions),
        "total_destinations": len(destinations),
        "categories": filtered_attractions["category"].nunique(),
        "regions": filtered_attractions["region"].nunique(),
        "quality_warnings": " | ".join(warnings),
    }

    dashboard_summary_df = pd.DataFrame([dashboard_summary])
    dashboard_summary_df.to_csv(DASHBOARD_SUMMARY_CSV, index=False)

    # Build and save seasonal popularity summary
    seasonal_popularity = create_seasonal_popularity_summary(seasonal)
    seasonal_popularity.to_csv(SEASONAL_POPULARITY_CSV, index=False)

    print("Dashboard data exported successfully.")
    print("Quality control:")
    for warning in warnings:
        print(f"- {warning}")

    return {
        "category_summary": category_summary,
        "region_summary": region_summary,
        "budget_summary": budget_summary,
        "must_sees_hidden_gems": must_sees_hidden_gems,
        "seasonal": seasonal,
        "seasonal_popularity": seasonal_popularity,
        "dashboard_summary": dashboard_summary_df,
        "warnings": warnings,
    }