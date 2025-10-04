"""Temporal analysis for outage patterns (time-of-day, seasonality)."""

from typing import Dict, List, Optional

import pandas as pd

from ..utils import get_config, get_logger

logger = get_logger(__name__)


def add_temporal_features(df: pd.DataFrame, datetime_col: str = "start_time") -> pd.DataFrame:
    """
    Add temporal features (hour, day of week, month, season) to DataFrame.

    Args:
        df: Input DataFrame with datetime column
        datetime_col: Name of datetime column

    Returns:
        DataFrame with added temporal features
    """
    df_temporal = df.copy()
    dt = pd.to_datetime(df_temporal[datetime_col])

    df_temporal["hour"] = dt.dt.hour
    df_temporal["day_of_week"] = dt.dt.dayofweek  # Monday=0, Sunday=6
    df_temporal["day_name"] = dt.dt.day_name()
    df_temporal["month"] = dt.dt.month
    df_temporal["month_name"] = dt.dt.month_name()
    df_temporal["year"] = dt.dt.year
    df_temporal["quarter"] = dt.dt.quarter
    df_temporal["week_of_year"] = dt.dt.isocalendar().week
    df_temporal["is_weekend"] = dt.dt.dayofweek >= 5

    # Add season
    df_temporal["season"] = df_temporal["month"].map(get_season)

    # Add time of day bucket
    df_temporal["time_of_day"] = df_temporal["hour"].map(get_time_of_day_bucket)

    logger.debug("Added temporal features")
    return df_temporal


def get_season(month: int) -> str:
    """
    Map month to season.

    Args:
        month: Month number (1-12)

    Returns:
        Season name
    """
    config = get_config()
    seasons = config.get("analysis.seasons", {})

    for season, months in seasons.items():
        if month in months:
            return season

    return "unknown"


def get_time_of_day_bucket(hour: int) -> str:
    """
    Map hour to time-of-day bucket.

    Args:
        hour: Hour (0-23)

    Returns:
        Time of day bucket name
    """
    config = get_config()
    time_buckets = config.get("analysis.time_of_day", {})

    for bucket_name, hour_range in time_buckets.items():
        if hour_range[0] <= hour < hour_range[1]:
            return bucket_name

    return "unknown"


def analyze_hourly_patterns(df: pd.DataFrame, metric: str = "event_count") -> pd.DataFrame:
    """
    Analyze outage patterns by hour of day.

    Args:
        df: DataFrame with temporal features
        metric: Metric to analyze ('event_count', 'total_customers', 'avg_duration')

    Returns:
        DataFrame with hourly statistics
    """
    if "hour" not in df.columns:
        df = add_temporal_features(df)

    if metric == "event_count":
        hourly = df.groupby("hour").size().reset_index(name="count")
    elif metric == "total_customers":
        hourly = df.groupby("hour")["customers_affected"].sum().reset_index(name="total_customers")
    elif metric == "avg_duration":
        hourly = df.groupby("hour")["duration_minutes"].mean().reset_index(name="avg_duration_minutes")
    else:
        hourly = df.groupby("hour")[metric].mean().reset_index()

    # Calculate percentage
    if "count" in hourly.columns:
        hourly["percentage"] = hourly["count"] / hourly["count"].sum() * 100

    logger.info(f"Analyzed hourly patterns for {metric}")
    return hourly


def analyze_day_of_week_patterns(df: pd.DataFrame, metric: str = "event_count") -> pd.DataFrame:
    """
    Analyze outage patterns by day of week.

    Args:
        df: DataFrame with temporal features
        metric: Metric to analyze

    Returns:
        DataFrame with day-of-week statistics
    """
    if "day_of_week" not in df.columns:
        df = add_temporal_features(df)

    if metric == "event_count":
        daily = df.groupby(["day_of_week", "day_name"]).size().reset_index(name="count")
    elif metric == "total_customers":
        daily = (
            df.groupby(["day_of_week", "day_name"])["customers_affected"]
            .sum()
            .reset_index(name="total_customers")
        )
    elif metric == "avg_duration":
        daily = (
            df.groupby(["day_of_week", "day_name"])["duration_minutes"]
            .mean()
            .reset_index(name="avg_duration_minutes")
        )
    else:
        daily = df.groupby(["day_of_week", "day_name"])[metric].mean().reset_index()

    daily = daily.sort_values("day_of_week")

    logger.info(f"Analyzed day-of-week patterns for {metric}")
    return daily


def analyze_seasonal_patterns(df: pd.DataFrame, metric: str = "event_count") -> pd.DataFrame:
    """
    Analyze outage patterns by season.

    Args:
        df: DataFrame with temporal features
        metric: Metric to analyze

    Returns:
        DataFrame with seasonal statistics
    """
    if "season" not in df.columns:
        df = add_temporal_features(df)

    if metric == "event_count":
        seasonal = df.groupby("season").size().reset_index(name="count")
    elif metric == "total_customers":
        seasonal = df.groupby("season")["customers_affected"].sum().reset_index(name="total_customers")
    elif metric == "avg_duration":
        seasonal = df.groupby("season")["duration_minutes"].mean().reset_index(name="avg_duration_minutes")
    else:
        seasonal = df.groupby("season")[metric].mean().reset_index()

    # Sort by typical season order
    season_order = ["winter", "spring", "summer", "fall"]
    seasonal["season"] = pd.Categorical(seasonal["season"], categories=season_order, ordered=True)
    seasonal = seasonal.sort_values("season")

    logger.info(f"Analyzed seasonal patterns for {metric}")
    return seasonal


def analyze_monthly_trends(df: pd.DataFrame, groupby_cols: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Analyze monthly trends in outage KPIs.

    Args:
        df: DataFrame with outage events
        groupby_cols: Additional columns to group by (e.g., ['feeder_id'])

    Returns:
        DataFrame with monthly aggregated metrics
    """
    if "month" not in df.columns or "year" not in df.columns:
        df = add_temporal_features(df)

    group_cols = ["year", "month"]
    if groupby_cols:
        group_cols.extend(groupby_cols)

    monthly = (
        df.groupby(group_cols)
        .agg(
            {
                "event_id": "count",
                "duration_minutes": ["mean", "median", "sum"],
                "customers_affected": ["sum", "mean"],
            }
        )
        .reset_index()
    )

    monthly.columns = ["_".join(col).strip("_") for col in monthly.columns]

    # Create year-month column for easier plotting
    monthly["year_month"] = pd.to_datetime(
        monthly["year"].astype(str) + "-" + monthly["month"].astype(str).str.zfill(2) + "-01"
    )

    logger.info(f"Analyzed monthly trends: {len(monthly)} periods")
    return monthly


def identify_peak_periods(df: pd.DataFrame, threshold_percentile: float = 90) -> pd.DataFrame:
    """
    Identify peak outage periods based on event frequency or severity.

    Args:
        df: DataFrame with temporal features
        threshold_percentile: Percentile threshold for defining peaks

    Returns:
        DataFrame with peak periods
    """
    if "hour" not in df.columns:
        df = add_temporal_features(df)

    # Aggregate by hour and day
    hourly_counts = df.groupby(["year", "month", "day_of_week", "hour"]).size().reset_index(name="event_count")

    # Calculate threshold
    threshold = hourly_counts["event_count"].quantile(threshold_percentile / 100)

    # Identify peaks
    peaks = hourly_counts[hourly_counts["event_count"] >= threshold].copy()
    peaks["percentile"] = threshold_percentile

    logger.info(f"Identified {len(peaks)} peak periods (>= {threshold_percentile}th percentile)")
    return peaks


def calculate_time_to_restore_stats(df: pd.DataFrame, groupby_cols: Optional[List[str]] = None) -> pd.DataFrame:
    """
    Calculate time-to-restore statistics.

    Args:
        df: DataFrame with duration_minutes
        groupby_cols: Columns to group by (e.g., ['season', 'time_of_day'])

    Returns:
        DataFrame with restoration time statistics
    """
    if groupby_cols:
        stats = (
            df.groupby(groupby_cols)["duration_minutes"]
            .agg(["count", "mean", "median", "std", "min", "max"])
            .reset_index()
        )

        # Add percentiles
        percentiles = df.groupby(groupby_cols)["duration_minutes"].quantile([0.25, 0.75, 0.90, 0.95]).unstack()
        percentiles.columns = [f"p{int(c*100)}" for c in percentiles.columns]
        stats = stats.merge(percentiles.reset_index(), on=groupby_cols)
    else:
        duration_data = df["duration_minutes"].describe(percentiles=[0.25, 0.5, 0.75, 0.90, 0.95])
        stats = pd.DataFrame([duration_data]).T.reset_index()
        stats.columns = ["metric", "value"]

    logger.info(f"Calculated time-to-restore statistics")
    return stats
