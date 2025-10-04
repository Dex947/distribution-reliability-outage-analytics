"""Main pipeline script to run end-to-end reliability analysis."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.analysis import (
    add_temporal_features,
    analyze_hourly_patterns,
    analyze_monthly_trends,
    analyze_seasonal_patterns,
    calculate_correlations,
    merge_weather_data,
)
from src.ingestion import (
    create_synthetic_events_from_eia,
    generate_weather_data,
    load_eia861_reliability,
    parse_eia861_reliability_to_standard,
)
from src.kpi import calculate_all_kpis, calculate_cens, sensitivity_analysis
from src.standardize import standardize_outage_data
from src.utils import get_data_info, setup_logging, write_data
from src.visualization import (
    plot_cens_sensitivity,
    plot_kpi_distribution,
    plot_monthly_trends,
    plot_pareto_worst_feeders,
    plot_weather_correlation,
)

# Setup logging
logger = setup_logging()


def main():
    """Run the complete reliability analysis pipeline."""
    logger.info("=" * 80)
    logger.info("Starting Distribution Reliability & Outage Cost Analytics Pipeline")
    logger.info("=" * 80)

    # =========================================================================
    # STEP 1: Load EIA 861 Reliability Data
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 1: Loading EIA 861 Reliability Data")
    logger.info("=" * 80)

    eia_file = "data/raw/Reliability_2022.xlsx"
    logger.info(f"Loading from: {eia_file}")

    raw_eia = load_eia861_reliability(eia_file, year=2022)
    logger.info(f"Loaded {len(raw_eia)} utility records")

    # Parse to standard format
    utility_stats = parse_eia861_reliability_to_standard(raw_eia)
    logger.info(f"Parsed {len(utility_stats)} utilities with reliability data")

    # Save utility statistics
    write_data(utility_stats, "data/interim/eia861_utility_stats.parquet")
    logger.info("Saved utility statistics to data/interim/eia861_utility_stats.parquet")

    # =========================================================================
    # STEP 2: Create Synthetic Events from Utility Statistics
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 2: Creating Synthetic Outage Events from EIA Statistics")
    logger.info("=" * 80)

    # Create events that match the reported SAIDI/SAIFI values
    events_raw = create_synthetic_events_from_eia(
        utility_stats.head(50),  # Use first 50 utilities for faster processing
        n_events_per_utility=20,
    )
    logger.info(f"Created {len(events_raw)} synthetic outage events")

    # Save raw events
    write_data(events_raw, "data/raw/outage_events_synthetic.parquet")
    logger.info("Saved raw events to data/raw/outage_events_synthetic.parquet")

    # =========================================================================
    # STEP 3: Standardize Outage Data
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 3: Standardizing Outage Event Data")
    logger.info("=" * 80)

    # Already in standard format, but run through standardization pipeline
    column_mapping = {}  # Already standardized

    events = standardize_outage_data(
        events_raw, column_mapping, timezone="UTC", deduplicate=True
    )

    logger.info(f"Standardized {len(events)} events")
    info = get_data_info(events)
    logger.info(f"Data shape: {info['shape']}")
    logger.info(f"Memory usage: {info['memory_usage_mb']:.2f} MB")

    # Save standardized events
    write_data(events, "data/interim/events_standardized.parquet")
    logger.info("Saved standardized events to data/interim/events_standardized.parquet")

    # =========================================================================
    # STEP 4: Generate Weather Data
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 4: Generating Weather Data")
    logger.info("=" * 80)

    weather = generate_weather_data("2022-01-01", "2022-12-31")
    logger.info(f"Generated {len(weather)} days of weather data")

    # Save weather data
    write_data(weather, "data/interim/weather_2022.parquet")
    logger.info("Saved weather data to data/interim/weather_2022.parquet")

    # =========================================================================
    # STEP 5: Calculate Reliability KPIs
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 5: Calculating Reliability KPIs (SAIDI, SAIFI, CAIDI)")
    logger.info("=" * 80)

    # System-wide KPIs
    kpis_overall = calculate_all_kpis(events, customer_base=50000, exclude_momentary=True)
    logger.info(f"System-wide SAIDI: {kpis_overall['saidi_minutes'].values[0]:.2f} minutes/customer")
    logger.info(f"System-wide SAIFI: {kpis_overall['saifi'].values[0]:.4f} interruptions/customer")
    logger.info(f"System-wide CAIDI: {kpis_overall['caidi_minutes'].values[0]:.2f} minutes/interruption")

    # KPIs by feeder
    kpis_by_feeder = calculate_all_kpis(
        events, customer_base=1000, groupby_cols=["feeder_id"], exclude_momentary=True
    )
    logger.info(f"Calculated KPIs for {len(kpis_by_feeder)} feeders")

    # Save KPIs
    write_data(kpis_by_feeder, "data/processed/kpi_by_feeder.parquet")
    logger.info("Saved feeder KPIs to data/processed/kpi_by_feeder.parquet")

    # Add temporal features for monthly analysis
    events = add_temporal_features(events, "start_time")

    # Monthly KPIs
    kpis_monthly = calculate_all_kpis(
        events,
        customer_base=50000,
        groupby_cols=["year", "month"],
        exclude_momentary=True,
    )
    logger.info(f"Calculated monthly KPIs for {len(kpis_monthly)} periods")

    write_data(kpis_monthly, "data/processed/kpi_monthly.parquet")
    logger.info("Saved monthly KPIs to data/processed/kpi_monthly.parquet")

    # =========================================================================
    # STEP 6: Calculate CENS
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 6: Calculating Cost of Energy Not Supplied (CENS)")
    logger.info("=" * 80)

    # Overall CENS
    cens_overall = calculate_cens(events, voll=10.0, customer_type_col="customer_type")
    logger.info(f"Total ENS: {cens_overall['ens_kwh'].values[0]:,.0f} kWh")
    logger.info(f"Total CENS (VOLL=$10/kWh): ${cens_overall['cens_usd'].values[0]:,.2f}")

    # CENS by feeder
    cens_by_feeder = calculate_cens(
        events, voll=10.0, customer_type_col="customer_type", groupby_cols=["feeder_id"]
    )

    write_data(cens_by_feeder, "data/processed/cens_by_feeder.parquet")
    logger.info("Saved CENS by feeder to data/processed/cens_by_feeder.parquet")

    # Sensitivity analysis
    cens_sensitivity = sensitivity_analysis(
        events, voll_range=[1.0, 5.0, 10.0, 25.0, 50.0, 100.0], customer_type_col="customer_type"
    )

    write_data(cens_sensitivity, "data/processed/cens_sensitivity.parquet")
    logger.info("Saved CENS sensitivity analysis to data/processed/cens_sensitivity.parquet")

    # =========================================================================
    # STEP 7: Weather Correlation Analysis
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 7: Analyzing Weather Correlations")
    logger.info("=" * 80)

    # Merge weather data
    merged = merge_weather_data(events, weather, event_date_col="start_time", weather_date_col="date")
    logger.info(f"Merged {len(merged)} event-weather records")

    # Calculate correlations
    correlations = calculate_correlations(
        merged,
        outage_metrics=["duration_minutes", "customers_affected"],
        weather_vars=["precipitation_mm", "wind_speed_ms", "temperature_c"],
    )
    logger.info(f"Calculated {len(correlations)} correlation coefficients")
    logger.info("\nSignificant correlations (p<0.05):")
    sig_corr = correlations[correlations["significant"]]
    for _, row in sig_corr.iterrows():
        logger.info(
            f"  {row['outage_metric']} vs {row['weather_variable']}: "
            f"r={row['pearson_correlation']:.3f} (p={row['pearson_p_value']:.4f})"
        )

    write_data(correlations, "data/processed/weather_correlations.parquet")
    logger.info("Saved correlations to data/processed/weather_correlations.parquet")

    # =========================================================================
    # STEP 8: Temporal Analysis
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 8: Temporal Pattern Analysis")
    logger.info("=" * 80)

    # Hourly patterns
    hourly = analyze_hourly_patterns(events, metric="event_count")
    logger.info(f"Peak hour: {hourly.nlargest(1, 'count')['hour'].values[0]}:00")

    # Seasonal patterns
    seasonal = analyze_seasonal_patterns(events, metric="event_count")
    logger.info("Events by season:")
    for _, row in seasonal.iterrows():
        logger.info(f"  {row['season']}: {row['count']}")

    # Monthly trends
    monthly_trends = analyze_monthly_trends(events)
    write_data(monthly_trends, "data/processed/monthly_trends.parquet")
    logger.info("Saved monthly trends to data/processed/monthly_trends.parquet")

    # =========================================================================
    # STEP 9: Generate Visualizations
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("STEP 9: Generating Visualizations")
    logger.info("=" * 80)

    import matplotlib

    matplotlib.use("Agg")  # Non-interactive backend
    import matplotlib.pyplot as plt

    # 1. SAIDI distribution
    fig = plot_kpi_distribution(
        kpis_by_feeder, "saidi_minutes", title="SAIDI Distribution Across Feeders", output_file="saidi_distribution.png"
    )
    plt.close(fig)
    logger.info("Generated: outputs/saidi_distribution.png")

    # 2. SAIFI distribution
    fig = plot_kpi_distribution(
        kpis_by_feeder, "saifi", title="SAIFI Distribution Across Feeders", output_file="saifi_distribution.png"
    )
    plt.close(fig)
    logger.info("Generated: outputs/saifi_distribution.png")

    # 3. Pareto chart
    fig = plot_pareto_worst_feeders(
        kpis_by_feeder, feeder_col="feeder_id", metric_col="saidi_minutes", top_n=20, output_file="pareto_saidi.png"
    )
    plt.close(fig)
    logger.info("Generated: outputs/pareto_saidi.png")

    # 4. Weather correlation heatmap
    fig = plot_weather_correlation(correlations, output_file="weather_correlation.png")
    plt.close(fig)
    logger.info("Generated: outputs/weather_correlation.png")

    # 5. CENS sensitivity
    fig = plot_cens_sensitivity(cens_sensitivity, output_file="cens_sensitivity.png")
    plt.close(fig)
    logger.info("Generated: outputs/cens_sensitivity.png")

    # 6. Monthly trends
    if "year_month" in monthly_trends.columns:
        metric_cols = [
            col for col in monthly_trends.columns if col.startswith("event_id") or col.startswith("duration")
        ][:2]
        if metric_cols:
            fig = plot_monthly_trends(monthly_trends, metric_cols, output_file="monthly_trends.png")
            plt.close(fig)
            logger.info("Generated: outputs/monthly_trends.png")

    # =========================================================================
    # STEP 10: Summary Report
    # =========================================================================
    logger.info("\n" + "=" * 80)
    logger.info("PIPELINE COMPLETE - Summary")
    logger.info("=" * 80)

    logger.info(f"\nData Processed:")
    logger.info(f"  Total events: {len(events):,}")
    logger.info(f"  Total utilities: {len(utility_stats):,}")
    logger.info(f"  Total feeders: {len(kpis_by_feeder):,}")
    logger.info(f"  Date range: 2022-01-01 to 2022-12-31")

    logger.info(f"\nReliability Performance:")
    logger.info(f"  System SAIDI: {kpis_overall['saidi_minutes'].values[0]:.2f} min/customer")
    logger.info(f"  System SAIFI: {kpis_overall['saifi'].values[0]:.4f} int/customer")
    logger.info(f"  System CAIDI: {kpis_overall['caidi_minutes'].values[0]:.2f} min/int")

    logger.info(f"\nEconomic Impact:")
    logger.info(f"  Total ENS: {cens_overall['ens_kwh'].values[0]:,.0f} kWh")
    logger.info(f"  CENS (VOLL=$10/kWh): ${cens_overall['cens_usd'].values[0]:,.2f}")

    logger.info(f"\nOutputs Generated:")
    logger.info(f"  Processed data: 6 files in data/processed/")
    logger.info(f"  Visualizations: 6 figures in outputs/")
    logger.info(f"  Logs: outputs/project.log")

    logger.info("\n" + "=" * 80)
    logger.info("SUCCESS: Pipeline completed successfully!")
    logger.info("=" * 80)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Pipeline failed with error: {e}", exc_info=True)
        raise
