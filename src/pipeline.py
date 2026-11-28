import argparse
import logging
from src.extract import fetch_hourly_weather
from src.load import load_weather_to_duckdb
from src.transform import transform_weather_payload

logger = logging.getLogger(__name__)


def run_pipeline(
    latitude: float = 19.0330,
    longitude: float = 73.0297,
    timezone: str = "Asia/Kolkata",
    db_path: str = "weather_warehouse.duckdb",
    sql_summary_path: str = "sql/daily_summary.sql",
) -> int:
    """Execute end-to-end weather extraction, validation, and DuckDB loading."""
    logger.info(
        "Starting weather pipeline for (%s, %s) -> %s",
        latitude,
        longitude,
        db_path,
    )
    payload = fetch_hourly_weather(
        latitude=latitude,
        longitude=longitude,
        timezone=timezone,
    )
    clean_rows = transform_weather_payload(
        payload=payload,
        latitude=latitude,
        longitude=longitude,
    )
    loaded_count = load_weather_to_duckdb(
        rows=clean_rows,
        db_path=db_path,
        sql_summary_path=sql_summary_path,
    )
    logger.info("Pipeline completed: %s rows loaded into %s", loaded_count, db_path)
    return loaded_count


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Open-Meteo hourly weather pipeline into DuckDB."
    )
    parser.add_argument("--latitude", type=float, default=19.0330)
    parser.add_argument("--longitude", type=float, default=73.0297)
    parser.add_argument("--timezone", type=str, default="Asia/Kolkata")
    parser.add_argument("--db-path", type=str, default="weather_warehouse.duckdb")
    return parser.parse_args()


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    args = _parse_args()
    run_pipeline(
        latitude=args.latitude,
        longitude=args.longitude,
        timezone=args.timezone,
        db_path=args.db_path,
    )


if __name__ == "__main__":
    main()