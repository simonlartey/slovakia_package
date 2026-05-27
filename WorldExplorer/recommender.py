import pandas as pd
import matplotlib.pyplot as plt

from WorldExplorer.config import DESTINATIONS_CSV, MATCH_RESULTS_CSV
from WorldExplorer.llm import destination_motivation


MONTH_TO_SEASON = {
    "december": "winter",
    "january": "winter",
    "february": "winter",
    "march": "spring",
    "april": "spring",
    "may": "spring",
    "june": "summer",
    "july": "summer",
    "august": "summer",
    "september": "autumn",
    "october": "autumn",
    "november": "autumn",
}


def split_values(value):
    """Split semicolon-separated CSV values into a list."""
    if pd.isna(value):
        return []

    return [item.strip() for item in str(value).split(";")]


def budget_score(user_budget, destination_budget):
    """Score how well the destination budget level matches the user budget."""
    levels = {
        "backpacker": 1,
        "mid-range": 2,
        "luxury": 3,
    }

    user_level = levels.get(user_budget, 2)
    destination_level = levels.get(destination_budget, 2)
    difference = abs(user_level - destination_level)

    if difference == 0:
        return 100
    if difference == 1:
        return 65

    return 30


def interest_score(user_interests, destination_categories):
    """Score how many of the user's interests match the destination categories."""
    if not user_interests:
        return 0

    matches = set(user_interests).intersection(set(destination_categories))
    return round((len(matches) / len(user_interests)) * 100, 2)


def season_score(user_period, best_seasons):
    """Score whether the user's travel period matches the destination's best seasons."""
    user_period = str(user_period).lower()

    if user_period in best_seasons:
        return 100

    user_season = MONTH_TO_SEASON.get(user_period)

    if user_season in best_seasons:
        return 100

    return 40


def company_score(user_company, suitable_companies):
    """Score whether the destination suits the user's travel company."""
    return 100 if user_company in suitable_companies else 50


def mobility_score(user_mobility, mobility_options):
    """Score whether the destination works with the user's mobility choice."""
    return 100 if user_mobility in mobility_options else 45


def travel_time_score(minutes):
    """Score destinations based on travel time from the airport."""
    if minutes <= 30:
        return 100
    if minutes <= 60:
        return 85
    if minutes <= 90:
        return 70
    if minutes <= 120:
        return 55

    return 40


def accommodation_cost_score(user_budget, avg_cost_per_night):
    """Score whether the average accommodation cost fits the user's budget."""
    if user_budget == "backpacker":
        ideal_cost = 45
    elif user_budget == "mid-range":
        ideal_cost = 75
    else:
        ideal_cost = 120

    difference = abs(avg_cost_per_night - ideal_cost)
    score = 100 - difference

    return max(35, min(100, round(score, 2)))


def create_motivation(destination, profile, score_parts):
    """Create a short destination motivation using the LLM helper."""
    return destination_motivation(destination, profile, score_parts)


def calculate_match_score(destination, profile):
    """Calculate the final weighted match score for one destination."""
    score_parts = {
        "interest_score": interest_score(
            profile["interests"],
            destination["categories"],
        ),
        "season_score": season_score(
            profile["travel_period"],
            destination["best_seasons"],
        ),
        "budget_score": budget_score(
            profile["budget"],
            destination["budget_level"],
        ),
        "company_score": company_score(
            profile["travel_company"],
            destination["suitable_companies"],
        ),
        "mobility_score": mobility_score(
            profile["mobility"],
            destination["mobility_options"],
        ),
        "travel_time_score": travel_time_score(
            destination["airport_travel_time_minutes"],
        ),
        "cost_score": accommodation_cost_score(
            profile["budget"],
            destination["avg_cost_per_night"],
        ),
    }

    final_score = (
        score_parts["interest_score"] * 0.25
        + score_parts["season_score"] * 0.15
        + score_parts["budget_score"] * 0.10
        + score_parts["company_score"] * 0.10
        + score_parts["mobility_score"] * 0.10
        + score_parts["travel_time_score"] * 0.15
        + score_parts["cost_score"] * 0.15
    )

    return round(final_score, 2), score_parts


def load_destinations():
    """Load destination data from the CSV file."""
    destinations = pd.read_csv(DESTINATIONS_CSV)

    list_columns = [
        "categories",
        "best_seasons",
        "suitable_companies",
        "mobility_options",
    ]

    for column in list_columns:
        destinations[column] = destinations[column].apply(split_values)

    return destinations


def plot_match_scores(results):
    """Save a bar chart of the top-5 destination match scores."""
    chart_path = MATCH_RESULTS_CSV.parent / "match_scores.png"

    plt.figure(figsize=(10, 6))
    plt.bar(results["name"], results["match_score"])
    plt.title("Top 5 Destination Match Scores")
    plt.xlabel("Destination")
    plt.ylabel("Match Score")
    plt.ylim(0, 100)
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()


def match_destinations(profile):
    """Match a traveller profile to the top five destinations."""
    destinations = load_destinations()
    results = []

    for _, row in destinations.iterrows():
        destination = row.to_dict()
        match_score, score_parts = calculate_match_score(destination, profile)

        results.append(
            {
                "name": destination["name"],
                "region": destination["region"],
                "match_score": match_score,
                "motivation": create_motivation(destination, profile, score_parts),
                "airport_travel_time_minutes": destination[
                    "airport_travel_time_minutes"
                ],
                "avg_cost_per_night": destination["avg_cost_per_night"],
                "interest_score": score_parts["interest_score"],
                "season_score": score_parts["season_score"],
                "budget_score": score_parts["budget_score"],
                "company_score": score_parts["company_score"],
                "mobility_score": score_parts["mobility_score"],
                "travel_time_score": score_parts["travel_time_score"],
                "cost_score": score_parts["cost_score"],
            }
        )

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by="match_score",
        ascending=False,
    ).head(5)

    results_df.to_csv(MATCH_RESULTS_CSV, index=False)
    plot_match_scores(results_df)

    return results_df