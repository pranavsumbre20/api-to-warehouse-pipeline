import logging
from typing import Any
from pydantic import BaseModel, Field, ValidationError

logger = logging.getLogger(__name__)


class HourlyWeatherRecord(BaseModel):
    location_key: str
    observed_at: str
    temperature_c: float = Field(ge=-90.0, le=60.0)
    humidity_pct: float = Field(ge=0.0, le=100.0)
    precipitation_mm: float = Field(default=0.0, ge=0.0)


def transform_weather_payload(
    payload: dict[str, Any],
    latitude: float,
    longitude: float,
) -> list[dict[str, Any]]:
    """Convert columnar Open-Meteo hourly arrays into validated flat records."""
    hourly = payload.get("hourly")
    if not isinstance(hourly, dict):
        raise ValueError("Invalid payload: 'hourly' must be a dictionary")

    times = hourly.get("time", [])
    temps = hourly.get("temperature_2m", [])
    humidities = hourly.get("relative_humidity_2m", [])
    precipitations = hourly.get("precipitation")
    if precipitations is None:
        precipitations = [0.0] * len(times)

    location_key = f"{latitude:.4f},{longitude:.4f}"
    clean_rows: list[dict[str, Any]] = []

    for ts, temp, hum, precip in zip(times, temps, humidities, precipitations):
        try:
            record = HourlyWeatherRecord(
                location_key=location_key,
                observed_at=ts,
                temperature_c=temp,
                humidity_pct=hum,
                precipitation_mm=0.0 if precip is None else precip,
            )
            clean_rows.append(record.model_dump())
        except ValidationError as exc:
            logger.warning("Skipping invalid row at %s: %s", ts, exc)

    logger.info("Transformed %s valid hourly weather records", len(clean_rows))
    return clean_rows