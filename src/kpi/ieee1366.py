"""IEEE 1366 reliability indices calculation (SAIDI, SAIFI, CAIDI)."""

from typing import Dict, Optional, Tuple

import pandas as pd

from ..utils import get_config, get_logger

logger = get_logger(__name__)


def classify_outage_type(
    duration_minutes: pd.Series, momentary_threshold: Optional[float] = None
) -> pd.Series:
    """
    Classify outages as momentary or sustained based on duration.

    Args:
        duration_minutes: Series of outage durations in minutes
        momentary_threshold: Threshold in minutes (default from config)

    Returns:
        Series with 'momentary' or 'sustained' classification
    """
    if momentary_threshold is None:
        config = get_config()
        momentary_threshold = config.get("kpi.momentary_threshold_minutes", 5)

    return pd.Series(
        ["momentary" if d < momentary_threshold else "sustained" for d in duration_minutes],
        index=duration_minutes.index,
    )


def calculate_saidi(
    events_df: pd.DataFrame,
    customer_base: Optional[int] = None,
    groupby_cols: Optional[list[str]] = None,
) -> pd.DataFrame:
    """
    Calculate SAIDI (System Average Interruption Duration Index).

    SAIDI = Sum of (Customer Interruption Durations) / Total Number of Customers Served

    Args:
        events_df: DataFrame with columns: duration_minutes, customers_affected
        customer_base: Total customers served (default from config)
        groupby_cols: Columns to group by (e.g., ['feeder_id', 'month'])

    Returns:
        DataFrame with SAIDI values (in minutes)
    """
    config = get_config()

    if customer_base is None:
        customer_base = config.get("kpi.default_customer_base", 10000)

    # Calculate customer-minutes
    events_df = events_df.copy()
    events_df["customer_minutes"] = (
        events_df["duration_minutes"] * events_df["customers_affected"]
    )

    if groupby_cols:
        saidi = (
            events_df.groupby(groupby_cols)["customer_minutes"].sum() / customer_base
        ).reset_index(name="saidi_minutes")
    else:
        total_customer_minutes = events_df["customer_minutes"].sum()
        saidi = pd.DataFrame({"saidi_minutes": [total_customer_minutes / customer_base]})

    logger.debug(f"Calculated SAIDI for {len(saidi)} groups")
    return saidi


def calculate_saifi(
    events_df: pd.DataFrame,
    customer_base: Optional[int] = None,
    groupby_cols: Optional[list[str]] = None,
) -> pd.DataFrame:
    """
    Calculate SAIFI (System Average Interruption Frequency Index).

    SAIFI = Total Number of Customer Interruptions / Total Number of Customers Served

    Args:
        events_df: DataFrame with columns: customers_affected
        customer_base: Total customers served (default from config)
        groupby_cols: Columns to group by (e.g., ['feeder_id', 'month'])

    Returns:
        DataFrame with SAIFI values (interruptions per customer)
    """
    config = get_config()

    if customer_base is None:
        customer_base = config.get("kpi.default_customer_base", 10000)

    if groupby_cols:
        saifi = (
            events_df.groupby(groupby_cols)["customers_affected"].sum() / customer_base
        ).reset_index(name="saifi")
    else:
        total_interruptions = events_df["customers_affected"].sum()
        saifi = pd.DataFrame({"saifi": [total_interruptions / customer_base]})

    logger.debug(f"Calculated SAIFI for {len(saifi)} groups")
    return saifi


def calculate_caidi(
    saidi_df: pd.DataFrame, saifi_df: pd.DataFrame, merge_cols: Optional[list[str]] = None
) -> pd.DataFrame:
    """
    Calculate CAIDI (Customer Average Interruption Duration Index).

    CAIDI = SAIDI / SAIFI = Average outage duration per interruption

    Args:
        saidi_df: DataFrame with SAIDI values
        saifi_df: DataFrame with SAIFI values
        merge_cols: Columns to merge on (if grouped data)

    Returns:
        DataFrame with CAIDI values (in minutes)
    """
    if merge_cols:
        caidi = pd.merge(saidi_df, saifi_df, on=merge_cols)
    else:
        caidi = pd.concat([saidi_df, saifi_df], axis=1)

    caidi["caidi_minutes"] = caidi["saidi_minutes"] / caidi["saifi"]

    # Handle division by zero
    caidi["caidi_minutes"] = caidi["caidi_minutes"].replace([float("inf"), -float("inf")], 0)

    logger.debug(f"Calculated CAIDI for {len(caidi)} groups")
    return caidi


def calculate_all_kpis(
    events_df: pd.DataFrame,
    customer_base: Optional[int] = None,
    groupby_cols: Optional[list[str]] = None,
    exclude_momentary: bool = True,
) -> pd.DataFrame:
    """
    Calculate all IEEE 1366 KPIs (SAIDI, SAIFI, CAIDI).

    Args:
        events_df: DataFrame with outage events
        customer_base: Total customers served
        groupby_cols: Columns to group by
        exclude_momentary: If True, exclude momentary outages from calculation

    Returns:
        DataFrame with all KPIs
    """
    events = events_df.copy()

    # Classify outage types
    if "outage_type" not in events.columns:
        events["outage_type"] = classify_outage_type(events["duration_minutes"])

    # Filter for sustained outages if requested
    if exclude_momentary:
        logger.info(f"Excluding momentary outages from KPI calculation")
        events = events[events["outage_type"] == "sustained"]

    # Calculate KPIs
    saidi = calculate_saidi(events, customer_base, groupby_cols)
    saifi = calculate_saifi(events, customer_base, groupby_cols)

    # Merge and calculate CAIDI
    if groupby_cols:
        kpis = pd.merge(saidi, saifi, on=groupby_cols)
    else:
        kpis = pd.concat([saidi, saifi], axis=1)

    kpis["caidi_minutes"] = kpis["saidi_minutes"] / kpis["saifi"]
    kpis["caidi_minutes"] = kpis["caidi_minutes"].replace([float("inf"), -float("inf")], 0)

    logger.info(f"Calculated all KPIs for {len(kpis)} groups")
    return kpis


def calculate_kpis_with_exclusions(
    events_df: pd.DataFrame,
    customer_base: Optional[int] = None,
    groupby_cols: Optional[list[str]] = None,
    exclude_major_events: bool = True,
    major_event_threshold_beta: float = 2.5,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Calculate KPIs with IEEE 1366 major event exclusion logic.

    Major Event Day (MED) threshold: TMED = α + β * σ
    where α = mean SAIDI, β = 2.5 (IEEE recommendation), σ = std dev SAIDI

    Args:
        events_df: DataFrame with outage events
        customer_base: Total customers served
        groupby_cols: Columns to group by
        exclude_major_events: If True, exclude major event days
        major_event_threshold_beta: Beta parameter for MED threshold (IEEE: 2.5)

    Returns:
        Tuple of (KPIs without major events, KPIs with major events)
    """
    # Calculate KPIs with all events
    kpis_all = calculate_all_kpis(events_df, customer_base, groupby_cols)

    if not exclude_major_events:
        return kpis_all, kpis_all

    # Calculate major event threshold
    mean_saidi = kpis_all["saidi_minutes"].mean()
    std_saidi = kpis_all["saidi_minutes"].std()
    med_threshold = mean_saidi + major_event_threshold_beta * std_saidi

    logger.info(f"Major Event Day threshold: {med_threshold:.2f} minutes")

    # Filter out major events
    major_event_mask = kpis_all["saidi_minutes"] > med_threshold
    logger.info(f"Identified {major_event_mask.sum()} major event periods")

    # Recalculate without major events
    if groupby_cols and major_event_mask.any():
        # Get event IDs from non-major event periods
        non_major_periods = kpis_all[~major_event_mask]
        events_filtered = events_df.merge(non_major_periods[groupby_cols], on=groupby_cols)
        kpis_without_major = calculate_all_kpis(events_filtered, customer_base, groupby_cols)
    else:
        kpis_without_major = kpis_all

    return kpis_without_major, kpis_all
