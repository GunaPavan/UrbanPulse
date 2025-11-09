"""
urban_pulse.analytics.insights
------------------------------
Computes city-level summaries and air quality alerts from aggregated data.
"""

from __future__ import annotations
import pandas as pd


def compute_city_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute temperature, humidity, and AQI summaries per city.

    Returns min, max, mean, and delta (change over time) for richer insights.
    """
    if df.empty:
        return pd.DataFrame(
            columns=["city", "temp_mean", "temp_min", "temp_max",
                     "humidity_mean", "aqi_mean", "aqi_min", "aqi_max", "aqi_delta"]
        )

    grouped = df.groupby("city").agg(
        temp_mean=("temperature", "mean"),
        temp_min=("temperature", "min"),
        temp_max=("temperature", "max"),
        humidity_mean=("humidity", "mean"),
        aqi_mean=("aqi", "mean"),
        aqi_min=("aqi", "min"),
        aqi_max=("aqi", "max"),
        first_aqi=("aqi", "first"),
        last_aqi=("aqi", "last"),
    )

    grouped["aqi_delta"] = (grouped["last_aqi"] - grouped["first_aqi"]).round(2)
    grouped = grouped.drop(columns=["first_aqi", "last_aqi"])
    return grouped.round(2).reset_index()


def detect_aqi_alerts(df: pd.DataFrame, threshold: int = 100) -> pd.DataFrame:
    """
    Detect timestamps where AQI exceeds the threshold.
    Adds severity classification for context.
    """
    if df.empty:
        return pd.DataFrame(columns=["city", "timestamp", "aqi", "severity"])

    alerts = df.loc[df["aqi"] > threshold, ["city", "timestamp", "aqi"]].copy()

    def classify_aqi(aqi: float) -> str:
        if aqi <= 50:
            return "Good"
        elif aqi <= 100:
            return "Moderate"
        elif aqi <= 150:
            return "Unhealthy (Sensitive)"
        elif aqi <= 200:
            return "Unhealthy"
        elif aqi <= 300:
            return "Very Unhealthy"
        else:
            return "Hazardous"

    alerts["severity"] = alerts["aqi"].apply(classify_aqi)
    return alerts.sort_values(by=["city", "timestamp"]).reset_index(drop=True)
