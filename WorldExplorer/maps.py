import pandas as pd
import folium
from folium.plugins import HeatMap

from WorldExplorer.config import (
    ATTRACTIONS_CSV,
    ATTRACTIONS_MAP_HTML,
    CATEGORY_COLORS,
)


def load_attractions():
    return pd.read_csv(ATTRACTIONS_CSV)


def filter_attractions(attractions, profile=None, region=None):
    filtered = attractions.copy()

    if profile is not None:
        interests = profile.get("interests", [])
        if interests:
            filtered = filtered[filtered["category"].isin(interests)]

    if region is not None:
        filtered = filtered[
            filtered["region"].str.lower() == region.lower()
        ]

    return filtered


def create_popup(row):
    return f"""
    <b>{row['name']}</b><br>
    <b>Category:</b> {row['category']}<br>
    <b>Region:</b> {row['region']}<br>
    <b>Review:</b> {row['average_review']} / 5<br>
    <p>{row['description']}</p>
    <a href="{row['link']}" target="_blank">More info</a>
    """


def add_legend(travel_map):
    legend_html = """
    <div style="
        position: fixed;
        bottom: 40px;
        left: 40px;
        width: 220px;
        background-color: white;
        border: 2px solid grey;
        z-index: 9999;
        font-size: 14px;
        padding: 10px;
    ">
    <b>Attraction Categories</b><br>
    """

    for category, color in CATEGORY_COLORS.items():
        legend_html += f"""
        <span style="color:{color}; font-size:18px;">●</span>
        {category}<br>
        """

    legend_html += "</div>"
    travel_map.get_root().html.add_child(folium.Element(legend_html))


def add_info_bar(travel_map, attractions):
    category_counts = attractions["category"].value_counts()

    info_html = """
    <div style="
        position: fixed;
        top: 20px;
        right: 40px;
        width: 260px;
        background-color: white;
        border: 2px solid grey;
        z-index: 9999;
        font-size: 14px;
        padding: 10px;
    ">
    <b>Visible Attractions</b><br>
    """

    for category, count in category_counts.items():
        info_html += f"{category}: {count}<br>"

    info_html += "</div>"
    travel_map.get_root().html.add_child(folium.Element(info_html))


def attractions_map(profile=None, region=None):
    attractions = load_attractions()
    filtered = filter_attractions(attractions, profile, region)

    if filtered.empty:
        print("No attractions found for this profile or region.")
        return None

    travel_map = folium.Map(
        location=[48.8, 19.7],
        zoom_start=7,
        tiles="OpenStreetMap",
    )

    for _, row in filtered.iterrows():
        color = CATEGORY_COLORS.get(row["category"], "blue")

        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=folium.Popup(create_popup(row), max_width=300),
            tooltip=row["name"],
            icon=folium.Icon(color=color),
        ).add_to(travel_map)

    heat_data = filtered[
        ["latitude", "longitude", "popularity"]
    ].values.tolist()

    HeatMap(
        heat_data,
        name="Popularity Heatmap",
        radius=25,
        blur=15,
    ).add_to(travel_map)

    add_legend(travel_map)
    add_info_bar(travel_map, filtered)
    folium.LayerControl().add_to(travel_map)

    travel_map.save(ATTRACTIONS_MAP_HTML)

    print(f"Map saved to {ATTRACTIONS_MAP_HTML}")
    return travel_map