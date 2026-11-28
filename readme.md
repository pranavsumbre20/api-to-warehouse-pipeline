
# API-to-Warehouse Weather Pipeline

An end-to-end Python data pipeline that fetches hourly weather data from **Open-Meteo** (defaulting to Navi Mumbai, `19.0330, 73.0297`), validates and flattens records with **Pydantic**, loads them idempotently into **DuckDB**, and aggregates a daily summary table in SQL.

## Project Structure

api-to-warehouse-pipeline/
├── src/
│   ├── __init__.py
│   ├── extract.py        # Fetches hourly forecast JSON from Open-Meteo
│   ├── transform.py      # Validates and flattens columnar arrays with Pydantic
│   ├── load.py           # Loads rows into DuckDB and runs SQL summary query
│   └── pipeline.py       # CLI entry point orchestrating extract, transform, load
├── sql/
│   └── daily_summary.sql # Aggregates hourly_weather into daily_weather_summary
├── tests/
│   ├── __init__.py
│   └── test_transform.py # Unit tests for schema validation and edge cases
├── .gitignore
├── requirements.txt
└── README.md