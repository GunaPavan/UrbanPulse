"""
urban_pulse.data.weather_api
----------------------------
Fetches current weather data from OpenWeatherMap API and
returns a pandas DataFrame with standardized structure.
"""

import os
import requests
import pandas as pd
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

OPENWEATHERMAP_API_KEY = os.getenv("OPENWEATHERMAP_API_KEY")


def get_weather(city: str, country: str = "IN") -> pd.DataFrame:
    """
    Fetch current weather snapshot for a city.

    Args:
        city (str): City name (e.g., "Hyderabad")
        country (str): Country code (default "IN")

    Returns:
        pd.DataFrame: Weather snapshot with ['city', 'temperature', 'humidity', 'timestamp']
    """
    url = (
        f"https://api.openweathermap.org/data/2.5/weather?q={city},{country}"
        f"&appid={OPENWEATHERMAP_API_KEY}&units=metric"
    )
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    df = pd.DataFrame(
        [
            {
                "city": city,
                "temperature": data["main"]["temp"],
                "humidity": data["main"]["humidity"],
                "timestamp": datetime.now(timezone.utc),
            }
        ]
    )
    return df
