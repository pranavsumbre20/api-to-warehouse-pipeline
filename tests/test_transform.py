import pytest
from src.transform import transform_weather_payload


def test_transform_valid_hourly_payload() -> None:
    payload = {
        "hourly": {
            "time": ["2026-11-28T00:00", "2026-11-28T01:00"],
            "temperature_2m": [25.5, 24.8],
            "relative_humidity_2m": [46.0, 50.5],
            "precipitation": [0.0, 1.2],
        }
    }

    rows = transform_weather_payload(payload, latitude=19.0330, longitude=73.0297)

    assert len(rows) == 2
    assert rows[0] == {
        "location_key": "19.0330,73.0297",
        "observed_at": "2026-11-28T00:00",
        "temperature_c": 25.5,
        "humidity_pct": 46.0,
        "precipitation_mm": 0.0,
    }
    assert rows[1]["precipitation_mm"] == 1.2


def test_transform_defaults_missing_and_null_precipitation_to_zero() -> None:
    payload_missing_key = {
        "hourly": {
            "time": ["2026-11-28T00:00"],
            "temperature_2m": [27.0],
            "relative_humidity_2m": [60.0],
        }
    }
    rows_missing = transform_weather_payload(payload_missing_key, 19.0330, 73.0297)
    assert rows_missing[0]["precipitation_mm"] == 0.0

    payload_null_value = {
        "hourly": {
            "time": ["2026-11-28T00:00"],
            "temperature_2m": [27.0],
            "relative_humidity_2m": [60.0],
            "precipitation": [None],
        }
    }
    rows_null = transform_weather_payload(payload_null_value, 19.0330, 73.0297)
    assert rows_null[0]["precipitation_mm"] == 0.0


def test_transform_skips_invalid_rows_and_keeps_valid_ones() -> None:
    payload = {
        "hourly": {
            "time": ["2026-11-28T00:00", "2026-11-28T01:00", "2026-11-28T02:00"],
            "temperature_2m": [26.0, 150.0, 25.0],  # 150.0 exceeds le=60.0
            "relative_humidity_pct": [55.0, 55.0, 55.0],
            "relative_humidity_2m": [55.0, 120.0, 58.0],  # 120.0 exceeds le=100.0
            "precipitation": [0.0, 0.0, -2.0],  # -2.0 violates ge=0.0
        }
    }

    rows = transform_weather_payload(payload, 19.0330, 73.0297)

    assert len(rows) == 1
    assert rows[0]["observed_at"] == "2026-11-28T00:00"


def test_transform_raises_on_missing_hourly_dict() -> None:
    with pytest.raises(ValueError, match="hourly"):
        transform_weather_payload({}, 19.0330, 73.0297)