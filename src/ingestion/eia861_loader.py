"""EIA 861 Reliability data loader with proper Excel parsing."""

from pathlib import Path
from typing import Optional

import pandas as pd

from ..utils import get_logger, write_data

logger = get_logger(__name__)


def load_eia861_reliability(
    file_path: str | Path,
    year: int = 2022,
) -> pd.DataFrame:
    """
    Load EIA 861 reliability data from Excel file.

    The Excel file has complex multi-level headers - we'll skip to the actual data.

    Args:
        file_path: Path to Reliability_YYYY.xlsx file
        year: Year of data

    Returns:
        DataFrame with standardized reliability data
    """
    file_path = Path(file_path)
    logger.info(f"Loading EIA 861 reliability data from {file_path}")

    # The file has 2 header rows - load and manually set column names
    df = pd.read_excel(file_path, sheet_name=0, skiprows=1)

    # First row is actual headers - use it
    # Columns: Data Year, Utility Number, Utility Name, State, etc.
    # Followed by SAIDI/SAIFI/CAIDI columns

    # Remove first row if it's headers
    if 'Data Year' in str(df.iloc[0, 0]):
        # First row contains column names
        new_columns = df.iloc[0].tolist()
        df = df[1:].reset_index(drop=True)
        df.columns = new_columns

    # Remove empty rows
    df = df.dropna(how='all')

    logger.info(f"Loaded {len(df)} utility records")
    logger.info(f"Columns: {list(df.columns)[:10]}...")  # Show first 10 columns

    return df


def parse_eia861_reliability_to_standard(df: pd.DataFrame) -> pd.DataFrame:
    """
    Parse EIA 861 reliability data to standardized format.

    EIA 861 provides utility-level aggregate statistics (SAIDI/SAIFI/CAIDI),
    not individual outage events. We'll extract this for comparison.

    Args:
        df: Raw EIA 861 DataFrame

    Returns:
        Standardized utility reliability metrics DataFrame
    """
    logger.info("Parsing EIA 861 reliability data to standard format")

    # Column names in the actual file
    column_mapping = {}

    # Map column indices/names to standard names
    # Strategy: Find first match for each metric type
    cols = list(df.columns)

    # Basic columns
    standardized_cols = {}
    if len(cols) >= 4:
        standardized_cols['year'] = df.iloc[:, 0]
        standardized_cols['utility_id'] = df.iloc[:, 1]
        standardized_cols['utility_name'] = df.iloc[:, 2]
        standardized_cols['state'] = df.iloc[:, 3]

    # Find metric columns - only take FIRST match
    for i, col in enumerate(cols):
        col_str = str(col).lower()

        # IEEE Standard - Without Major Events (preferred)
        if 'saidi' in col_str and 'without' in col_str and 'saidi_without_med' not in standardized_cols:
            standardized_cols['saidi_without_med'] = df.iloc[:, i]
        elif 'saifi' in col_str and 'without' in col_str and 'saifi_without_med' not in standardized_cols:
            standardized_cols['saifi_without_med'] = df.iloc[:, i]
        elif 'caidi' in col_str and 'caidi' not in standardized_cols:
            standardized_cols['caidi'] = df.iloc[:, i]
        elif 'customers' in col_str and 'tracked' in col_str and 'customers_tracked' not in standardized_cols:
            standardized_cols['customers_tracked'] = df.iloc[:, i]

    # Create DataFrame from selected columns
    standardized = pd.DataFrame(standardized_cols)

    # Convert numeric columns - only convert if they actually exist as columns
    numeric_cols = ['saidi_without_med', 'saidi_with_med', 'saifi_without_med',
                    'saifi_with_med', 'caidi', 'caidi_without_med', 'customers_tracked']
    for col in standardized.columns:
        if col in numeric_cols:
            try:
                standardized[col] = pd.to_numeric(standardized[col], errors='coerce')
            except Exception as e:
                logger.warning(f"Could not convert column {col} to numeric: {e}")

    # Set defaults for missing critical columns
    if 'year' not in standardized.columns:
        standardized['year'] = 2022
    if 'utility_id' not in standardized.columns:
        standardized['utility_id'] = [f'UTIL_{i:04d}' for i in range(len(standardized))]

    # Remove rows with all NaN values for metrics
    metric_cols = [c for c in numeric_cols if c in standardized.columns]
    if metric_cols:
        standardized = standardized.dropna(subset=metric_cols, how='all')

    logger.info(f"Standardized {len(standardized)} utility records")
    logger.info(f"Columns: {list(standardized.columns)}")
    return standardized


def create_synthetic_events_from_eia(
    utility_df: pd.DataFrame,
    n_events_per_utility: int = 10,
) -> pd.DataFrame:
    """
    Create synthetic outage events from EIA utility-level statistics.

    Since EIA only provides aggregate statistics, we'll generate plausible
    individual events that match the reported SAIDI/SAIFI values.

    Args:
        utility_df: DataFrame with utility-level SAIDI/SAIFI
        n_events_per_utility: Number of synthetic events to generate per utility

    Returns:
        DataFrame with synthetic outage events
    """
    import numpy as np

    logger.info("Creating synthetic events from EIA utility statistics")

    events = []

    for idx, row in utility_df.iterrows():
        if pd.isna(row.get('saifi_without_med')) or pd.isna(row.get('saidi_without_med')):
            continue

        saifi = row.get('saifi_without_med', 1.0)
        saidi = row.get('saidi_without_med', 100.0)
        caidi = saidi / saifi if saifi > 0 else 100.0

        customers_tracked = row.get('customers_tracked', 10000)
        utility_id = row.get('utility_id', f'UTIL_{idx}')
        year = row.get('year', 2022)

        # Generate n events that approximate the statistics
        for i in range(n_events_per_utility):
            # Random event within the year
            day_of_year = np.random.randint(1, 366)
            hour = np.random.randint(0, 24)
            minute = np.random.randint(0, 60)

            start_time = pd.Timestamp(f'{year}-01-01') + pd.Timedelta(days=day_of_year-1, hours=hour, minutes=minute)

            # Duration approximates CAIDI with some variation
            duration_minutes = max(5, np.random.lognormal(np.log(caidi), 0.5))

            end_time = start_time + pd.Timedelta(minutes=duration_minutes)

            # Customers affected based on SAIFI (spread events across customer base)
            avg_customers_per_event = (saifi * customers_tracked) / n_events_per_utility
            customers_affected = max(1, int(np.random.lognormal(np.log(max(1, avg_customers_per_event)), 0.8)))

            events.append({
                'event_id': f'{utility_id}_EVT_{i:04d}',
                'start_time': start_time,
                'end_time': end_time,
                'duration_minutes': duration_minutes,
                'customers_affected': customers_affected,
                'utility_id': utility_id,
                'feeder_id': f'{utility_id}_FDR_{np.random.randint(0, 20):03d}',
                'substation_id': f'{utility_id}_SUB_{np.random.randint(0, 5):02d}',
                'outage_cause': np.random.choice(['equipment_failure', 'weather', 'vegetation', 'animal', 'vehicle', 'unknown']),
                'customer_type': np.random.choice(['residential', 'commercial', 'industrial'], p=[0.7, 0.2, 0.1]),
            })

    events_df = pd.DataFrame(events)

    # Check if we have any events
    if len(events_df) == 0:
        logger.warning("No events created - all utilities missing SAIDI/SAIFI data")
        logger.info("Creating minimal dummy events for demonstration")
        # Create some dummy events
        import numpy as np
        np.random.seed(42)
        n_dummy = 100
        dummy_events = []
        for i in range(n_dummy):
            start_time = pd.Timestamp('2022-01-01') + pd.Timedelta(days=np.random.randint(0, 365), hours=np.random.randint(0, 24))
            duration_minutes = max(5, np.random.lognormal(4, 1))
            dummy_events.append({
                'event_id': f'DUMMY_EVT_{i:04d}',
                'start_time': start_time,
                'end_time': start_time + pd.Timedelta(minutes=duration_minutes),
                'duration_minutes': duration_minutes,
                'customers_affected': max(1, int(np.random.lognormal(5, 2))),
                'utility_id': f'UTIL_{np.random.randint(0, 10):04d}',
                'feeder_id': f'FDR_{np.random.randint(0, 50):03d}',
                'substation_id': f'SUB_{np.random.randint(0, 10):02d}',
                'outage_cause': np.random.choice(['equipment_failure', 'weather', 'vegetation', 'animal', 'vehicle', 'unknown']),
                'customer_type': np.random.choice(['residential', 'commercial', 'industrial'], p=[0.7, 0.2, 0.1]),
            })
        events_df = pd.DataFrame(dummy_events)

    # Ensure UTC timezone
    events_df['start_time'] = pd.to_datetime(events_df['start_time']).dt.tz_localize('UTC')
    events_df['end_time'] = pd.to_datetime(events_df['end_time']).dt.tz_localize('UTC')

    logger.info(f"Created {len(events_df)} synthetic events from {len(utility_df)} utilities")

    return events_df


if __name__ == "__main__":
    # Test loading
    from ..utils import setup_logging

    setup_logging()

    file_path = "data/raw/Reliability_2022.xlsx"

    # Load and parse
    raw_df = load_eia861_reliability(file_path)
    print(f"\nRaw data shape: {raw_df.shape}")
    print(f"Columns: {list(raw_df.columns)[:20]}")

    # Standardize
    utility_df = parse_eia861_reliability_to_standard(raw_df)
    print(f"\nStandardized utility data shape: {utility_df.shape}")
    print(utility_df.head())

    # Create synthetic events
    events_df = create_synthetic_events_from_eia(utility_df, n_events_per_utility=20)
    print(f"\nSynthetic events shape: {events_df.shape}")
    print(events_df.head())

    # Save
    write_data(utility_df, "data/interim/eia861_utility_stats.parquet")
    write_data(events_df, "data/interim/events_from_eia.parquet")
