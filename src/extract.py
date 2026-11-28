import logging
from typing import Any
import requests

logger = logging.getLogger(__name__)
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"


def fetch_hourly_weather(
    latitude: float,
    longitude: float,
    timezone: str = "Asia/Kolkata",
    timeout_seconds: int = 15,
) -> dict[str, Any]:
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation",
        "timezone": timezone,
        "forecast_days": 3,
    }
    response = requests.get(OPEN_METEO_URL, params=params, timeout=timeout_seconds)
    response.raise_for_status()
    payload: dict[str, Any] = response.json()

    if "hourly" not in payload or "time" not in payload["hourly"]:
        raise ValueError("Missing 'hourly.time' in API response")

    logger.info("Extracted %s raw hourly timestamps", len(payload["hourly"]["time"]))
    return payload