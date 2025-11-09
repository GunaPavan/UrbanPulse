"""
urban_pulse.data.data_manager
-----------------------------
Orchestrates combined fetching of weather and air quality data
into a single unified environmental snapshot.
"""

from urban_pulse.data.weather_api import get_weather
from urban_pulse.data.air_quality_api import get_air_quality
from urban_pulse.analytics.aggregator import aggregate_data
import pandas as pd


def get_environmental_snapshot(city: str, state: str, country: str) -> pd.DataFrame:
    """
    Fetch weather + air quality data for a given city and combine into one frame.
    Works with the standardized DataFrame structure from both APIs.
    """
    # --- Fetch from both APIs ---
    weather_df = get_weather(city, country)
    air_df = get_air_quality(city, state, country)

    # --- Merge the two sources ---
    merged_df = aggregate_data(weather_df, air_df)

    return merged_df
