"""Data schema standardization and validation."""

from datetime import datetime
from typing import Dict, List, Optional

import pandas as pd
from pydantic import BaseModel, Field, field_validator

from ..utils import get_logger

logger = get_logger(__name__)


class OutageEventSchema(BaseModel):
    """Schema for standardized outage event records."""

    event_id: str = Field(..., description="Unique event identifier")
    start_time: datetime = Field(..., description="Event start timestamp (UTC)")
    end_time: datetime = Field(..., description="Event end timestamp (UTC)")
    customers_affected: int = Field(..., ge=0, description="Number of customers affected")
    location_id: Optional[str] = Field(None, description="General location identifier")
    feeder_id: Optional[str] = Field(None, description="Feeder identifier")
    substation_id: Optional[str] = Field(None, description="Substation identifier")
    outage_cause: Optional[str] = Field(None, description="Cause of outage")
    weather_related: Optional[bool] = Field(None, description="Whether outage was weather-related")
    customer_type: Optional[str] = Field(None, description="Customer type (residential/commercial/industrial)")

    @field_validator("end_time")
    @classmethod
    def end_after_start(cls, v: datetime, info) -> datetime:
        """Validate that end_time is after start_time."""
        if "start_time" in info.data and v < info.data["start_time"]:
            raise ValueError("end_time must be after start_time")
        return v

    class Config:
        """Pydantic configuration."""
        str_strip_whitespace = True


def standardize_column_names(df: pd.DataFrame, column_mapping: Dict[str, str]) -> pd.DataFrame:
    """
    Standardize column names according to mapping.

    Args:
        df: Input DataFrame
        column_mapping: Dict mapping source columns to standard names

    Returns:
        DataFrame with standardized column names
    """
    df_standardized = df.copy()

    # Rename columns
    df_standardized = df_standardized.rename(columns=column_mapping)

    logger.debug(f"Standardized {len(column_mapping)} column names")
    return df_standardized


def validate_required_columns(df: pd.DataFrame, required_columns: List[str]) -> None:
    """
    Validate that DataFrame contains required columns.

    Args:
        df: DataFrame to validate
        required_columns: List of required column names

    Raises:
        ValueError: If any required columns are missing
    """
    missing_cols = set(required_columns) - set(df.columns)

    if missing_cols:
        raise ValueError(f"Missing required columns: {missing_cols}")

    logger.debug(f"Validated {len(required_columns)} required columns")


def parse_datetime_columns(
    df: pd.DataFrame,
    datetime_columns: List[str],
    format: Optional[str] = None,
    timezone: str = "UTC",
) -> pd.DataFrame:
    """
    Parse and standardize datetime columns.

    Args:
        df: Input DataFrame
        datetime_columns: List of column names to parse as datetime
        format: Datetime format string (auto-infer if None)
        timezone: Target timezone (default UTC)

    Returns:
        DataFrame with parsed datetime columns
    """
    df_parsed = df.copy()

    for col in datetime_columns:
        if col not in df_parsed.columns:
            logger.warning(f"Datetime column not found: {col}")
            continue

        # Parse datetime
        df_parsed[col] = pd.to_datetime(df_parsed[col], format=format, errors="coerce")

        # Convert to timezone
        if df_parsed[col].dt.tz is None:
            df_parsed[col] = df_parsed[col].dt.tz_localize(timezone)
        else:
            df_parsed[col] = df_parsed[col].dt.tz_convert(timezone)

        logger.debug(f"Parsed datetime column: {col} (timezone: {timezone})")

    return df_parsed


def calculate_duration(df: pd.DataFrame, start_col: str = "start_time", end_col: str = "end_time") -> pd.DataFrame:
    """
    Calculate outage duration in minutes.

    Args:
        df: DataFrame with start and end time columns
        start_col: Name of start time column
        end_col: Name of end time column

    Returns:
        DataFrame with added duration_minutes column
    """
    df_with_duration = df.copy()

    df_with_duration["duration_minutes"] = (
        df_with_duration[end_col] - df_with_duration[start_col]
    ).dt.total_seconds() / 60.0

    # Handle invalid durations
    invalid_mask = df_with_duration["duration_minutes"] < 0
    if invalid_mask.any():
        logger.warning(f"Found {invalid_mask.sum()} events with negative duration, setting to 0")
        df_with_duration.loc[invalid_mask, "duration_minutes"] = 0

    logger.debug("Calculated event durations")
    return df_with_duration


def deduplicate_events(
    df: pd.DataFrame,
    id_columns: List[str] = ["event_id"],
    keep: str = "first",
) -> pd.DataFrame:
    """
    Remove duplicate events.

    Args:
        df: Input DataFrame
        id_columns: Columns that identify unique events
        keep: Which duplicate to keep ('first', 'last', False)

    Returns:
        Deduplicated DataFrame
    """
    initial_count = len(df)
    df_deduped = df.drop_duplicates(subset=id_columns, keep=keep)
    removed_count = initial_count - len(df_deduped)

    if removed_count > 0:
        logger.warning(f"Removed {removed_count} duplicate events ({removed_count/initial_count*100:.1f}%)")

    return df_deduped


def handle_missing_values(
    df: pd.DataFrame,
    strategy: Dict[str, str] = None,
) -> pd.DataFrame:
    """
    Handle missing values according to strategy.

    Args:
        df: Input DataFrame
        strategy: Dict mapping column names to strategies ('drop', 'fill_zero', 'fill_mean', etc.)

    Returns:
        DataFrame with handled missing values
    """
    if strategy is None:
        strategy = {}

    df_handled = df.copy()

    for col, method in strategy.items():
        if col not in df_handled.columns:
            continue

        missing_count = df_handled[col].isnull().sum()
        if missing_count == 0:
            continue

        if method == "drop":
            df_handled = df_handled.dropna(subset=[col])
            logger.debug(f"Dropped {missing_count} rows with missing {col}")
        elif method == "fill_zero":
            df_handled[col] = df_handled[col].fillna(0)
            logger.debug(f"Filled {missing_count} missing {col} with 0")
        elif method == "fill_mean":
            df_handled[col] = df_handled[col].fillna(df_handled[col].mean())
            logger.debug(f"Filled {missing_count} missing {col} with mean")
        elif method == "fill_median":
            df_handled[col] = df_handled[col].fillna(df_handled[col].median())
            logger.debug(f"Filled {missing_count} missing {col} with median")
        elif method.startswith("fill_"):
            fill_value = method.split("_", 1)[1]
            df_handled[col] = df_handled[col].fillna(fill_value)
            logger.debug(f"Filled {missing_count} missing {col} with '{fill_value}'")

    return df_handled


def standardize_outage_data(
    df: pd.DataFrame,
    column_mapping: Dict[str, str],
    timezone: str = "UTC",
    deduplicate: bool = True,
) -> pd.DataFrame:
    """
    Complete standardization pipeline for outage data.

    Args:
        df: Raw outage data
        column_mapping: Dict mapping source columns to standard schema
        timezone: Target timezone
        deduplicate: Whether to remove duplicate events

    Returns:
        Standardized DataFrame
    """
    logger.info(f"Starting standardization of {len(df)} events")

    # Standardize columns
    df_std = standardize_column_names(df, column_mapping)

    # Validate required columns
    required_cols = ["event_id", "start_time", "end_time", "customers_affected"]
    validate_required_columns(df_std, required_cols)

    # Parse datetime columns
    df_std = parse_datetime_columns(df_std, ["start_time", "end_time"], timezone=timezone)

    # Calculate duration
    df_std = calculate_duration(df_std)

    # Handle missing values
    missing_strategy = {
        "customers_affected": "fill_zero",
        "location_id": "fill_unknown",
    }
    df_std = handle_missing_values(df_std, missing_strategy)

    # Deduplicate
    if deduplicate:
        df_std = deduplicate_events(df_std)

    logger.info(f"Standardization complete: {len(df_std)} events")
    return df_std
