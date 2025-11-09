"""
urban_pulse.data.air_quality_api
--------------------------------
Fetches current air quality data from AirVisual API and
returns a pandas DataFrame with standardized structure.
"""

import os
import requests
import pandas as pd
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

AIRVISUAL_API_KEY = os.getenv("AIRVISUAL_API_KEY")


def get_air_quality(city: str, state: str, country: str) -> pd.DataFrame:
    """
    Fetch current air quality data for the given location.

    Args:
        city (str): City name
        state (str): State name
        country (str): Country name

    Returns:
        pd.DataFrame: Air quality data with columns ['city', 'aqi', 'timestamp']
    """
    url = (
        f"https://api.airvisual.com/v2/city?"
        f"city={city}&state={state}&country={country}&key={AIRVISUAL_API_KEY}"
    )
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    current_data = data.get("data", {}).get("current", {}).get("pollution", {})

    df = pd.DataFrame(
        [
            {
                "city": city,
                "aqi": current_data.get("aqius"),
                "timestamp": datetime.now(timezone.utc),
            }
        ]
    )
    return df
