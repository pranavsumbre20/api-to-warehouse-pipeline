from pathlib import Path
from typing import Any
import duckdb


def load_weather_to_duckdb(
    rows: list[dict[str, Any]],
    db_path: str = "weather_warehouse.duckdb",
    sql_summary_path: str = "sql/daily_summary.sql",
) -> int:
    """Load validated hourly weather rows into DuckDB and refresh daily summary."""
    if not rows:
        return 0

    with duckdb.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS hourly_weather (
                location_key VARCHAR,
                observed_at VARCHAR,
                temperature_c DOUBLE,
                humidity_pct DOUBLE,
                precipitation_mm DOUBLE
            )
            """
        )

        location_key = rows[0]["location_key"]
        conn.execute(
            "DELETE FROM hourly_weather WHERE location_key = ?",
            [location_key],
        )

        conn.executemany(
            """
            INSERT INTO hourly_weather (
                location_key, observed_at, temperature_c, humidity_pct, precipitation_mm
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    r["location_key"],
                    r["observed_at"],
                    r["temperature_c"],
                    r["humidity_pct"],
                    r["precipitation_mm"],
                )
                for r in rows
            ],
        )

        summary_sql = Path(sql_summary_path).read_text(encoding="utf-8")
        conn.execute(summary_sql)

    return len(rows)