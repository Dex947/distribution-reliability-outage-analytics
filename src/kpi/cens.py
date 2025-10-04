"""Cost of Energy Not Supplied (CENS) calculation."""

from typing import Dict, Optional

import pandas as pd

from ..utils import get_config, get_logger

logger = get_logger(__name__)


def estimate_unsupplied_energy(
    events_df: pd.DataFrame,
    avg_load_per_customer: Optional[Dict[str, float]] = None,
    customer_type_col: str = "customer_type",
) -> pd.Series:
    """
    Estimate energy not supplied (ENS) in kWh.

    ENS = customers_affected * avg_load_per_customer * (duration_hours)

    Args:
        events_df: DataFrame with outage events
        avg_load_per_customer: Dict mapping customer type to avg load (kW)
        customer_type_col: Column name for customer type classification

    Returns:
        Series with ENS in kWh
    """
    config = get_config()

    if avg_load_per_customer is None:
        avg_load_per_customer = config.get("kpi.avg_load_per_customer", {})

    events = events_df.copy()
    events["duration_hours"] = events["duration_minutes"] / 60.0

    # If customer type not available, use default residential load
    if customer_type_col not in events.columns:
        default_load = avg_load_per_customer.get("residential", 1.5)
        logger.warning(f"Customer type not specified, using default load: {default_load} kW")
        events["avg_load_kw"] = default_load
    else:
        events["avg_load_kw"] = events[customer_type_col].map(avg_load_per_customer)

    # Calculate ENS
    events["ens_kwh"] = (
        events["customers_affected"] * events["avg_load_kw"] * events["duration_hours"]
    )

    logger.debug(f"Calculated ENS for {len(events)} events")
    return events["ens_kwh"]


def calculate_cens(
    events_df: pd.DataFrame,
    voll: Optional[float] = None,
    avg_load_per_customer: Optional[Dict[str, float]] = None,
    customer_type_col: str = "customer_type",
    groupby_cols: Optional[list[str]] = None,
) -> pd.DataFrame:
    """
    Calculate Cost of Energy Not Supplied (CENS).

    CENS = ENS * VOLL (Value of Lost Load)

    Args:
        events_df: DataFrame with outage events
        voll: Value of lost load in $/kWh (default from config)
        avg_load_per_customer: Dict mapping customer type to avg load (kW)
        customer_type_col: Column name for customer type
        groupby_cols: Columns to group by

    Returns:
        DataFrame with CENS values
    """
    config = get_config()

    if voll is None:
        voll = config.get("kpi.voll.default", 10.0)

    events = events_df.copy()

    # Calculate ENS
    events["ens_kwh"] = estimate_unsupplied_energy(
        events, avg_load_per_customer, customer_type_col
    )

    # Calculate CENS
    events["cens_usd"] = events["ens_kwh"] * voll

    if groupby_cols:
        cens_df = events.groupby(groupby_cols).agg(
            {"ens_kwh": "sum", "cens_usd": "sum", "customers_affected": "sum"}
        ).reset_index()
    else:
        cens_df = pd.DataFrame(
            {
                "ens_kwh": [events["ens_kwh"].sum()],
                "cens_usd": [events["cens_usd"].sum()],
                "customers_affected": [events["customers_affected"].sum()],
            }
        )

    logger.info(
        f"Calculated CENS: ${cens_df['cens_usd'].sum():,.2f} "
        f"({cens_df['ens_kwh'].sum():,.0f} kWh @ ${voll}/kWh)"
    )
    return cens_df


def sensitivity_analysis(
    events_df: pd.DataFrame,
    voll_range: Optional[list[float]] = None,
    avg_load_per_customer: Optional[Dict[str, float]] = None,
    customer_type_col: str = "customer_type",
    groupby_cols: Optional[list[str]] = None,
) -> pd.DataFrame:
    """
    Perform CENS sensitivity analysis across range of VOLL values.

    Args:
        events_df: DataFrame with outage events
        voll_range: List of VOLL values to test ($/kWh)
        avg_load_per_customer: Dict mapping customer type to avg load (kW)
        customer_type_col: Column name for customer type
        groupby_cols: Columns to group by

    Returns:
        DataFrame with CENS for each VOLL value
    """
    config = get_config()

    if voll_range is None:
        voll_range = config.get("kpi.voll.sensitivity_range", [1.0, 5.0, 10.0, 25.0, 50.0, 100.0])

    results = []

    for voll in voll_range:
        cens_df = calculate_cens(
            events_df, voll, avg_load_per_customer, customer_type_col, groupby_cols
        )
        cens_df["voll"] = voll
        results.append(cens_df)

    sensitivity_df = pd.concat(results, ignore_index=True)

    logger.info(f"Completed sensitivity analysis for {len(voll_range)} VOLL values")
    return sensitivity_df


def calculate_cens_by_customer_type(
    events_df: pd.DataFrame,
    voll_by_type: Optional[Dict[str, float]] = None,
    avg_load_per_customer: Optional[Dict[str, float]] = None,
    customer_type_col: str = "customer_type",
    groupby_cols: Optional[list[str]] = None,
) -> pd.DataFrame:
    """
    Calculate CENS with different VOLL values per customer type.

    Args:
        events_df: DataFrame with outage events
        voll_by_type: Dict mapping customer type to VOLL ($/kWh)
        avg_load_per_customer: Dict mapping customer type to avg load (kW)
        customer_type_col: Column name for customer type
        groupby_cols: Columns to group by

    Returns:
        DataFrame with CENS by customer type
    """
    config = get_config()

    if voll_by_type is None:
        voll_by_type = {
            "residential": config.get("kpi.voll.residential", 3.5),
            "commercial": config.get("kpi.voll.commercial", 25.0),
            "industrial": config.get("kpi.voll.industrial", 50.0),
        }

    if avg_load_per_customer is None:
        avg_load_per_customer = config.get("kpi.avg_load_per_customer", {})

    events = events_df.copy()

    # Estimate ENS
    events["ens_kwh"] = estimate_unsupplied_energy(
        events, avg_load_per_customer, customer_type_col
    )

    # Apply VOLL by customer type
    if customer_type_col in events.columns:
        events["voll"] = events[customer_type_col].map(voll_by_type)
    else:
        logger.warning("Customer type not available, using default VOLL")
        events["voll"] = voll_by_type.get("residential", 3.5)

    events["cens_usd"] = events["ens_kwh"] * events["voll"]

    # Group by customer type and other specified columns
    if groupby_cols:
        group_cols = [customer_type_col] + groupby_cols if customer_type_col in events.columns else groupby_cols
    else:
        group_cols = [customer_type_col] if customer_type_col in events.columns else None

    if group_cols:
        cens_df = events.groupby(group_cols).agg(
            {"ens_kwh": "sum", "cens_usd": "sum", "customers_affected": "sum"}
        ).reset_index()
    else:
        cens_df = pd.DataFrame(
            {
                "ens_kwh": [events["ens_kwh"].sum()],
                "cens_usd": [events["cens_usd"].sum()],
                "customers_affected": [events["customers_affected"].sum()],
            }
        )

    logger.info(f"Calculated CENS by customer type: ${cens_df['cens_usd'].sum():,.2f}")
    return cens_df
