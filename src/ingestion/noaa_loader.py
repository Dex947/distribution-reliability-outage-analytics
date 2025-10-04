"""NOAA weather data loader - generates representative weather data."""

from pathlib import Path

import numpy as np
import pandas as pd

from ..utils import get_logger, write_data

logger = get_logger(__name__)


def generate_weather_data(
    start_date: str = "2022-01-01",
    end_date: str = "2022-12-31",
    station_id: str = "STATION_001",
) -> pd.DataFrame:
    """
    Generate realistic weather data for demonstration.

    In production, this would fetch from NOAA API or download CSV files.
    For now, we generate plausible weather patterns.

    Args:
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        station_id: Weather station identifier

    Returns:
        DataFrame with daily weather data
    """
    logger.info(f"Generating weather data from {start_date} to {end_date}")

    # Create date range
    dates = pd.date_range(start_date, end_date, freq='D')

    # Generate realistic weather patterns
    n_days = len(dates)

    # Temperature (Celsius) - seasonal pattern
    day_of_year = np.array([d.dayofyear for d in dates])
    temp_base = 15 + 15 * np.sin(2 * np.pi * (day_of_year - 80) / 365)  # Seasonal
    temperature_c = temp_base + np.random.normal(0, 5, n_days)  # Add noise

    # Precipitation (mm) - occasional rain with some heavy events
    precipitation_mm = np.random.gamma(2, 2, n_days)  # Gamma distribution
    precipitation_mm[precipitation_mm < 1] = 0  # No rain most days

    # Add some severe weather events (>25mm)
    n_severe_precip = int(n_days * 0.05)  # 5% severe precipitation days
    severe_days = np.random.choice(n_days, n_severe_precip, replace=False)
    precipitation_mm[severe_days] = np.random.uniform(25, 100, n_severe_precip)

    # Wind speed (m/s) - correlated with precipitation
    wind_speed_ms = 3 + 2 * np.random.random(n_days)  # Base wind
    wind_speed_ms[precipitation_mm > 10] += np.random.uniform(5, 10, (precipitation_mm > 10).sum())  # Higher in storms

    # Gust speed (m/s) - higher than sustained wind
    gust_speed_ms = wind_speed_ms + np.random.uniform(2, 8, n_days)

    # Add some severe wind events
    n_severe_wind = int(n_days * 0.03)  # 3% severe wind days
    severe_wind_days = np.random.choice(n_days, n_severe_wind, replace=False)
    wind_speed_ms[severe_wind_days] = np.random.uniform(15, 25, n_severe_wind)
    gust_speed_ms[severe_wind_days] = np.random.uniform(20, 35, n_severe_wind)

    # Create DataFrame
    weather_df = pd.DataFrame({
        'date': dates,
        'station_id': station_id,
        'temperature_c': temperature_c,
        'precipitation_mm': precipitation_mm,
        'wind_speed_ms': wind_speed_ms,
        'gust_speed_ms': gust_speed_ms,
        'humidity_pct': np.random.uniform(40, 90, n_days),
    })

    # Round values
    weather_df['temperature_c'] = weather_df['temperature_c'].round(1)
    weather_df['precipitation_mm'] = weather_df['precipitation_mm'].round(1)
    weather_df['wind_speed_ms'] = weather_df['wind_speed_ms'].round(1)
    weather_df['gust_speed_ms'] = weather_df['gust_speed_ms'].round(1)
    weather_df['humidity_pct'] = weather_df['humidity_pct'].round(0)

    logger.info(f"Generated {len(weather_df)} days of weather data")
    logger.info(f"Severe precipitation days (>25mm): {(weather_df['precipitation_mm'] > 25).sum()}")
    logger.info(f"Severe wind days (>15 m/s): {(weather_df['wind_speed_ms'] > 15).sum()}")

    return weather_df


if __name__ == "__main__":
    from ..utils import setup_logging

    setup_logging()

    # Generate weather data
    weather_df = generate_weather_data("2022-01-01", "2022-12-31")
    print(weather_df.head(20))
    print(f"\nShape: {weather_df.shape}")
    print(f"\nSummary:\n{weather_df.describe()}")

    # Save
    write_data(weather_df, "data/interim/weather_2022.parquet")
    print("\nSaved to data/interim/weather_2022.parquet")
