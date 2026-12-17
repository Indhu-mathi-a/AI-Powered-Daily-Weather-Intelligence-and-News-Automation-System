from __future__ import annotations

from datetime import datetime
import logging
from typing import Any
import requests

LOGGER = logging.getLogger(__name__)
BASE_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_weather(latitude: float, longitude: float) -> dict[str, Any]:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m",
        "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max",
        "hourly": "precipitation_probability,precipitation,temperature_2m,weather_code",
        "forecast_days": 2,
        "timezone": "auto",
    }
    try:
        response = requests.get(BASE_URL, params=params, timeout=25)
        response.raise_for_status()
        payload = response.json()
        current, daily, hourly = payload["current"], payload["daily"], payload["hourly"]
        if not current.get("time") or not daily.get("time") or not hourly.get("time"):
            raise ValueError("required forecast arrays are empty")
        return {"payload": payload, "current": current, "daily": daily, "hourly": hourly,
                "timezone": payload["timezone"], "fetched_at": datetime.now().astimezone()}
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise RuntimeError(f"Weather data unavailable: {exc}") from exc
