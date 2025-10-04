"""Analysis modules for temporal patterns and weather correlation."""

from .temporal_analysis import (
    add_temporal_features,
    analyze_day_of_week_patterns,
    analyze_hourly_patterns,
    analyze_monthly_trends,
    analyze_seasonal_patterns,
    calculate_time_to_restore_stats,
    identify_peak_periods,
)
from .weather_correlation import (
    analyze_outage_by_weather_severity,
    calculate_correlations,
    calculate_lagged_correlations,
    identify_severe_weather_events,
    merge_weather_data,
)

__all__ = [
    # Temporal analysis
    "add_temporal_features",
    "analyze_hourly_patterns",
    "analyze_day_of_week_patterns",
    "analyze_seasonal_patterns",
    "analyze_monthly_trends",
    "identify_peak_periods",
    "calculate_time_to_restore_stats",
    # Weather correlation
    "merge_weather_data",
    "calculate_correlations",
    "identify_severe_weather_events",
    "analyze_outage_by_weather_severity",
    "calculate_lagged_correlations",
]
