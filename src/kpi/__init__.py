"""KPI calculation modules for reliability indices and CENS."""

from .cens import (
    calculate_cens,
    calculate_cens_by_customer_type,
    estimate_unsupplied_energy,
    sensitivity_analysis,
)
from .ieee1366 import (
    calculate_all_kpis,
    calculate_caidi,
    calculate_kpis_with_exclusions,
    calculate_saidi,
    calculate_saifi,
    classify_outage_type,
)

__all__ = [
    # IEEE 1366
    "classify_outage_type",
    "calculate_saidi",
    "calculate_saifi",
    "calculate_caidi",
    "calculate_all_kpis",
    "calculate_kpis_with_exclusions",
    # CENS
    "estimate_unsupplied_energy",
    "calculate_cens",
    "sensitivity_analysis",
    "calculate_cens_by_customer_type",
]
