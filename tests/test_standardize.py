"""Tests for data standardization modules."""

import pandas as pd
import pytest

from src.standardize import (
    calculate_duration,
    deduplicate_events,
    parse_datetime_columns,
    standardize_column_names,
    validate_required_columns,
)


@pytest.fixture
def sample_raw_data():
    """Create sample raw data for testing."""
    return pd.DataFrame(
        {
            "id": ["E1", "E2", "E3"],
            "begin": ["2023-01-01 10:00:00", "2023-01-02 14:00:00", "2023-01-03 08:00:00"],
            "finish": ["2023-01-01 11:00:00", "2023-01-02 16:00:00", "2023-01-03 09:30:00"],
            "customers": [100, 500, 200],
        }
    )


def test_standardize_column_names(sample_raw_data):
    """Test column name standardization."""
    column_mapping = {
        "id": "event_id",
        "begin": "start_time",
        "finish": "end_time",
        "customers": "customers_affected",
    }

    df = standardize_column_names(sample_raw_data, column_mapping)

    assert "event_id" in df.columns
    assert "start_time" in df.columns
    assert "end_time" in df.columns
    assert "customers_affected" in df.columns
    assert "id" not in df.columns


def test_validate_required_columns():
    """Test required column validation."""
    df = pd.DataFrame({"event_id": [1, 2], "start_time": [1, 2], "end_time": [1, 2]})

    # Should pass
    validate_required_columns(df, ["event_id", "start_time"])

    # Should fail
    with pytest.raises(ValueError, match="Missing required columns"):
        validate_required_columns(df, ["event_id", "start_time", "customers_affected"])


def test_parse_datetime_columns():
    """Test datetime parsing."""
    df = pd.DataFrame(
        {"event_id": ["E1", "E2"], "start_time": ["2023-01-01 10:00:00", "2023-01-02 14:00:00"]}
    )

    df_parsed = parse_datetime_columns(df, ["start_time"], timezone="UTC")

    assert pd.api.types.is_datetime64_any_dtype(df_parsed["start_time"])
    assert df_parsed["start_time"].dt.tz is not None


def test_calculate_duration():
    """Test duration calculation."""
    df = pd.DataFrame(
        {
            "start_time": pd.to_datetime(["2023-01-01 10:00:00", "2023-01-02 14:00:00"]),
            "end_time": pd.to_datetime(["2023-01-01 11:00:00", "2023-01-02 14:30:00"]),
        }
    )

    df_with_duration = calculate_duration(df)

    assert "duration_minutes" in df_with_duration.columns
    assert df_with_duration["duration_minutes"][0] == 60  # 1 hour
    assert df_with_duration["duration_minutes"][1] == 30  # 30 minutes


def test_deduplicate_events():
    """Test event deduplication."""
    df = pd.DataFrame(
        {
            "event_id": ["E1", "E2", "E1", "E3"],  # E1 duplicated
            "duration_minutes": [10, 20, 10, 30],
        }
    )

    df_deduped = deduplicate_events(df, id_columns=["event_id"])

    assert len(df_deduped) == 3  # Should have 3 unique events
    assert df_deduped["event_id"].is_unique


def test_calculate_duration_handles_negative():
    """Test that negative durations are handled."""
    df = pd.DataFrame(
        {
            "start_time": pd.to_datetime(["2023-01-01 11:00:00"]),  # End before start
            "end_time": pd.to_datetime(["2023-01-01 10:00:00"]),
        }
    )

    df_with_duration = calculate_duration(df)

    # Should be set to 0 for invalid durations
    assert df_with_duration["duration_minutes"][0] == 0
