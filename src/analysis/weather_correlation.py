"""Weather correlation analysis for outage events."""

from typing import Dict, List, Optional

import pandas as pd
from scipy import stats

from ..utils import get_config, get_logger

logger = get_logger(__name__)


def merge_weather_data(
    events_df: pd.DataFrame,
    weather_df: pd.DataFrame,
    event_date_col: str = "start_time",
    weather_date_col: str = "date",
    how: str = "left",
) -> pd.DataFrame:
    """
    Merge outage events with weather data.

    Args:
        events_df: DataFrame with outage events
        weather_df: DataFrame with weather data
        event_date_col: Column name for event date/time
        weather_date_col: Column name for weather date
        how: Merge method ('left', 'inner', etc.)

    Returns:
        Merged DataFrame
    """
    events = events_df.copy()
    weather = weather_df.copy()

    # Extract date from event timestamp
    events["event_date"] = pd.to_datetime(events[event_date_col]).dt.date

    # Ensure weather date is date type
    weather["weather_date"] = pd.to_datetime(weather[weather_date_col]).dt.date

    # Merge
    merged = events.merge(
        weather,
        left_on="event_date",
        right_on="weather_date",
        how=how,
    )

    logger.info(f"Merged {len(events)} events with weather data: {len(merged)} records")
    return merged


def calculate_correlations(
    merged_df: pd.DataFrame,
    outage_metrics: List[str] = None,
    weather_vars: List[str] = None,
) -> pd.DataFrame:
    """
    Calculate correlations between outage metrics and weather variables.

    Args:
        merged_df: DataFrame with merged outage and weather data
        outage_metrics: Outage metrics to analyze (e.g., 'duration_minutes', 'customers_affected')
        weather_vars: Weather variables to analyze

    Returns:
        DataFrame with correlation coefficients and p-values
    """
    config = get_config()

    if outage_metrics is None:
        outage_metrics = ["duration_minutes", "customers_affected"]

    if weather_vars is None:
        weather_vars = config.get("weather.noaa.variables", ["precipitation_mm", "wind_speed_ms"])

    results = []

    for metric in outage_metrics:
        if metric not in merged_df.columns:
            logger.warning(f"Outage metric not found: {metric}")
            continue

        for var in weather_vars:
            if var not in merged_df.columns:
                logger.warning(f"Weather variable not found: {var}")
                continue

            # Remove missing values
            valid_data = merged_df[[metric, var]].dropna()

            if len(valid_data) < 10:
                logger.warning(f"Insufficient data for correlation: {metric} vs {var}")
                continue

            # Calculate Pearson correlation
            corr, p_value = stats.pearsonr(valid_data[metric], valid_data[var])

            # Calculate Spearman correlation (for non-linear relationships)
            spearman_corr, spearman_p = stats.spearmanr(valid_data[metric], valid_data[var])

            results.append(
                {
                    "outage_metric": metric,
                    "weather_variable": var,
                    "pearson_correlation": corr,
                    "pearson_p_value": p_value,
                    "spearman_correlation": spearman_corr,
                    "spearman_p_value": spearman_p,
                    "n_observations": len(valid_data),
                    "significant": p_value < 0.05,
                }
            )

    correlation_df = pd.DataFrame(results)
    logger.info(f"Calculated {len(correlation_df)} correlations")
    return correlation_df


def identify_severe_weather_events(
    weather_df: pd.DataFrame, thresholds: Optional[Dict[str, float]] = None
) -> pd.DataFrame:
    """
    Identify severe weather events based on thresholds.

    Args:
        weather_df: DataFrame with weather data
        thresholds: Dict mapping weather variables to severity thresholds

    Returns:
        DataFrame with severe weather indicators
    """
    config = get_config()

    if thresholds is None:
        thresholds = config.get("weather.severe_weather_thresholds", {})

    weather = weather_df.copy()

    # Mark severe events
    weather["severe_precipitation"] = (
        weather.get("precipitation_mm", 0) > thresholds.get("precipitation_mm", 25.0)
    )
    weather["severe_wind"] = weather.get("wind_speed_ms", 0) > thresholds.get("wind_speed_ms", 15.0)
    weather["severe_gust"] = weather.get("gust_speed_ms", 0) > thresholds.get("gust_speed_ms", 20.0)

    # Overall severe weather flag
    weather["severe_weather"] = (
        weather["severe_precipitation"] | weather["severe_wind"] | weather["severe_gust"]
    )

    severe_count = weather["severe_weather"].sum()
    logger.info(f"Identified {severe_count} severe weather days ({severe_count/len(weather)*100:.1f}%)")

    return weather


def analyze_outage_by_weather_severity(
    events_df: pd.DataFrame, weather_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Compare outage metrics during severe vs. normal weather.

    Args:
        events_df: DataFrame with outage events
        weather_df: DataFrame with weather data (including severity flags)

    Returns:
        DataFrame with comparative statistics
    """
    # Merge events with weather
    merged = merge_weather_data(events_df, weather_df)

    if "severe_weather" not in merged.columns:
        merged = identify_severe_weather_events(merged)

    # Calculate statistics by weather severity
    stats_by_severity = (
        merged.groupby("severe_weather")
        .agg(
            {
                "event_id": "count",
                "duration_minutes": ["mean", "median", "std"],
                "customers_affected": ["mean", "median", "std"],
            }
        )
        .reset_index()
    )

    stats_by_severity.columns = ["_".join(col).strip("_") for col in stats_by_severity.columns]

    logger.info("Analyzed outage patterns by weather severity")
    return stats_by_severity


def calculate_lagged_correlations(
    events_df: pd.DataFrame,
    weather_df: pd.DataFrame,
    lags: Optional[List[int]] = None,
    metric: str = "event_count",
) -> pd.DataFrame:
    """
    Calculate correlations with lagged weather data.

    Args:
        events_df: DataFrame with outage events
        weather_df: DataFrame with weather data
        lags: List of lag days to test
        metric: Outage metric to correlate

    Returns:
        DataFrame with lagged correlations
    """
    config = get_config()

    if lags is None:
        lags = config.get("weather.lag_days", [0, 1, 2])

    # Aggregate events by date
    events = events_df.copy()
    events["event_date"] = pd.to_datetime(events["start_time"]).dt.date
    daily_events = events.groupby("event_date").size().reset_index(name="event_count")
    daily_events["event_date"] = pd.to_datetime(daily_events["event_date"])

    weather = weather_df.copy()
    weather["date"] = pd.to_datetime(weather["date"])

    results = []

    for lag in lags:
        # Shift weather data
        weather_lagged = weather.copy()
        weather_lagged["date"] = weather_lagged["date"] + pd.Timedelta(days=lag)

        # Merge with events
        merged = daily_events.merge(weather_lagged, left_on="event_date", right_on="date", how="inner")

        # Calculate correlations
        for weather_var in ["precipitation_mm", "wind_speed_ms", "gust_speed_ms"]:
            if weather_var not in merged.columns:
                continue

            valid_data = merged[[metric, weather_var]].dropna()

            if len(valid_data) < 10:
                continue

            corr, p_value = stats.pearsonr(valid_data[metric], valid_data[weather_var])

            results.append(
                {
                    "lag_days": lag,
                    "weather_variable": weather_var,
                    "correlation": corr,
                    "p_value": p_value,
                    "n_observations": len(valid_data),
                }
            )

    lagged_corr_df = pd.DataFrame(results)
    logger.info(f"Calculated lagged correlations for {len(lags)} lag periods")
    return lagged_corr_df
