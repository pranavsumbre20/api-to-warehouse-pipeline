CREATE OR REPLACE TABLE daily_weather_summary AS
SELECT
    location_key,
    CAST(observed_at AS TIMESTAMP)::DATE AS weather_date,
    ROUND(AVG(temperature_c), 2) AS avg_temp_c,
    ROUND(MIN(temperature_c), 2) AS min_temp_c,
    ROUND(MAX(temperature_c), 2) AS max_temp_c,
    ROUND(AVG(humidity_pct), 1) AS avg_humidity_pct,
    ROUND(SUM(precipitation_mm), 2) AS total_precip_mm
FROM hourly_weather
GROUP BY location_key, weather_date
ORDER BY weather_date;