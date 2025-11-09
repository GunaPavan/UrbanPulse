"""
urban_pulse.analytics.aggregator
--------------------------------
Merges and aligns weather and air quality data for unified analytics,
supporting both snapshot and trend datasets.
"""

from __future__ import annotations
import pandas as pd


def aggregate_data(weather_df: pd.DataFrame, air_df: pd.DataFrame, tolerance: str = "5min") -> pd.DataFrame:
    """
    Merge weather and air quality datasets on city and nearest timestamps.

    Args:
        weather_df: DataFrame with ['city', 'temperature', 'humidity', 'timestamp']
        air_df: DataFrame with ['city', 'aqi', 'timestamp']
        tolerance: Time window for aligning records (default '5min')

    Returns:
        pd.DataFrame: Unified dataset with ['city', 'timestamp', 'temperature', 'humidity', 'aqi']
    """
    required_weather_cols = {"city", "temperature", "humidity", "timestamp"}
    required_air_cols = {"city", "aqi", "timestamp"}

    if not required_weather_cols.issubset(weather_df.columns):
        raise ValueError(f"Missing weather columns: {required_weather_cols - set(weather_df.columns)}")
    if not required_air_cols.issubset(air_df.columns):
        raise ValueError(f"Missing air quality columns: {required_air_cols - set(air_df.columns)}")

    # Normalize timestamps
    weather_df["timestamp"] = pd.to_datetime(weather_df["timestamp"], errors="coerce")
    air_df["timestamp"] = pd.to_datetime(air_df["timestamp"], errors="coerce")

    # Sort both
    weather_df = weather_df.sort_values("timestamp")
    air_df = air_df.sort_values("timestamp")

    # Perform nearest merge by timestamp and city
    merged = pd.merge_asof(
        weather_df,
        air_df,
        on="timestamp",
        by="city",
        direction="nearest",
        tolerance=pd.to_timedelta(tolerance),
    )

    # Drop unmatched rows (no AQI data found)
    merged = merged.dropna(subset=["aqi"])

    return merged[["city", "timestamp", "temperature", "humidity", "aqi"]].reset_index(drop=True)
