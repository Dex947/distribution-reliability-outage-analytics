"""Advanced analytics for extracting hidden insights and actionable intelligence."""

from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from scipy import stats

from ..utils import get_logger

logger = get_logger(__name__)


def identify_reliability_clusters(
    kpi_df: pd.DataFrame, n_clusters: int = 3
) -> pd.DataFrame:
    """
    Cluster feeders by reliability performance using k-means.

    Args:
        kpi_df: DataFrame with SAIDI/SAIFI by feeder
        n_clusters: Number of clusters

    Returns:
        DataFrame with cluster assignments
    """
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler

    logger.info(f"Clustering feeders into {n_clusters} reliability groups")

    # Select features
    features = kpi_df[["saidi_minutes", "saifi"]].copy()
    features = features.dropna()

    # Standardize
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)

    # Cluster
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(features_scaled)

    # Add to dataframe
    result = kpi_df.copy()
    result.loc[features.index, "reliability_cluster"] = clusters

    # Label clusters by performance (0=best, n-1=worst)
    cluster_means = (
        result.groupby("reliability_cluster")[["saidi_minutes", "saifi"]]
        .mean()
        .mean(axis=1)
        .sort_values()
    )
    cluster_mapping = {
        old: new for new, old in enumerate(cluster_means.index)
    }
    result["reliability_cluster"] = result["reliability_cluster"].map(
        cluster_mapping
    )

    # Add labels
    labels = {0: "Excellent", 1: "Good", 2: "Poor"}
    result["reliability_label"] = result["reliability_cluster"].map(
        lambda x: labels.get(int(x), "Unknown") if pd.notna(x) else "Unknown"
    )

    logger.info(
        f"Cluster distribution: {result['reliability_label'].value_counts().to_dict()}"
    )

    return result


def detect_anomalous_events(
    events_df: pd.DataFrame, contamination: float = 0.1
) -> pd.DataFrame:
    """
    Detect anomalous outage events using Isolation Forest.

    Args:
        events_df: DataFrame with outage events
        contamination: Expected proportion of anomalies

    Returns:
        DataFrame with anomaly flags
    """
    from sklearn.ensemble import IsolationForest

    logger.info("Detecting anomalous outage events")

    # Select features
    features = events_df[["duration_minutes", "customers_affected"]].copy()
    features = features.dropna()

    # Fit isolation forest
    iso_forest = IsolationForest(
        contamination=contamination, random_state=42, n_jobs=-1
    )
    predictions = iso_forest.fit_predict(features)

    # Add to dataframe
    result = events_df.copy()
    result.loc[features.index, "is_anomaly"] = predictions == -1
    result["is_anomaly"] = result["is_anomaly"].fillna(False)

    anomaly_count = result["is_anomaly"].sum()
    logger.info(
        f"Detected {anomaly_count} anomalous events ({anomaly_count/len(result)*100:.1f}%)"
    )

    return result


def calculate_improvement_potential(
    kpi_df: pd.DataFrame, benchmark_percentile: float = 25
) -> pd.DataFrame:
    """
    Calculate improvement potential for each feeder vs benchmark.

    Args:
        kpi_df: DataFrame with feeder KPIs
        benchmark_percentile: Percentile to use as benchmark (lower is better)

    Returns:
        DataFrame with improvement metrics
    """
    logger.info(
        f"Calculating improvement potential vs {benchmark_percentile}th percentile"
    )

    result = kpi_df.copy()

    # Calculate benchmarks
    saidi_benchmark = result["saidi_minutes"].quantile(
        benchmark_percentile / 100
    )
    saifi_benchmark = result["saifi"].quantile(benchmark_percentile / 100)

    # Calculate gaps
    result["saidi_gap"] = result["saidi_minutes"] - saidi_benchmark
    result["saifi_gap"] = result["saifi"] - saifi_benchmark

    # Calculate improvement potential (only for feeders above benchmark)
    result["saidi_improvement_pct"] = np.where(
        result["saidi_gap"] > 0,
        (result["saidi_gap"] / result["saidi_minutes"]) * 100,
        0,
    )
    result["saifi_improvement_pct"] = np.where(
        result["saifi_gap"] > 0,
        (result["saifi_gap"] / result["saifi"]) * 100,
        0,
    )

    # Priority score (higher = more improvement needed)
    result["improvement_priority"] = (
        result["saidi_improvement_pct"] + result["saifi_improvement_pct"]
    )

    top_improvement = result.nlargest(10, "improvement_priority")
    logger.info(
        f"Top 10 feeders have avg improvement potential: "
        f"{top_improvement['improvement_priority'].mean():.1f}%"
    )

    return result


def analyze_outage_patterns(events_df: pd.DataFrame) -> Dict:
    """
    Analyze patterns in outage causes, durations, and impacts.

    Args:
        events_df: DataFrame with outage events

    Returns:
        Dictionary with pattern insights
    """
    logger.info("Analyzing outage patterns")

    insights = {}

    # Cause analysis
    if "outage_cause" in events_df.columns:
        cause_stats = (
            events_df.groupby("outage_cause")
            .agg(
                {
                    "event_id": "count",
                    "duration_minutes": ["mean", "median"],
                    "customers_affected": ["sum", "mean"],
                }
            )
            .round(2)
        )
        cause_stats.columns = [
            "_".join(col).strip("_") for col in cause_stats.columns
        ]

        # Top cause by frequency
        top_cause = cause_stats["event_id_count"].idxmax()
        insights["top_cause"] = {
            "cause": top_cause,
            "count": int(cause_stats.loc[top_cause, "event_id_count"]),
            "pct": float(
                cause_stats.loc[top_cause, "event_id_count"]
                / cause_stats["event_id_count"].sum()
                * 100
            ),
        }

        # Most severe cause (by customer impact)
        severe_cause = cause_stats["customers_affected_sum"].idxmax()
        insights["most_severe_cause"] = {
            "cause": severe_cause,
            "total_customers": int(
                cause_stats.loc[severe_cause, "customers_affected_sum"]
            ),
        }

    # Duration patterns
    insights["duration_quartiles"] = {
        "p25": float(events_df["duration_minutes"].quantile(0.25)),
        "p50": float(events_df["duration_minutes"].quantile(0.50)),
        "p75": float(events_df["duration_minutes"].quantile(0.75)),
        "p95": float(events_df["duration_minutes"].quantile(0.95)),
    }

    # Long duration events (>95th percentile)
    long_duration_threshold = events_df["duration_minutes"].quantile(0.95)
    long_events = events_df[
        events_df["duration_minutes"] > long_duration_threshold
    ]
    insights["long_duration_events"] = {
        "count": len(long_events),
        "threshold_minutes": float(long_duration_threshold),
        "avg_customers": float(long_events["customers_affected"].mean()),
    }

    # High impact events (>95th percentile customers)
    high_impact_threshold = events_df["customers_affected"].quantile(0.95)
    high_impact = events_df[
        events_df["customers_affected"] > high_impact_threshold
    ]
    insights["high_impact_events"] = {
        "count": len(high_impact),
        "threshold_customers": int(high_impact_threshold),
        "avg_duration_minutes": float(high_impact["duration_minutes"].mean()),
    }

    logger.info(f"Generated {len(insights)} pattern insights")
    return insights


def calculate_restoration_efficiency(events_df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate restoration efficiency metrics.

    Args:
        events_df: DataFrame with outage events

    Returns:
        DataFrame with efficiency metrics
    """
    logger.info("Calculating restoration efficiency")

    result = events_df.copy()

    # Calculate customers restored per minute
    result["restoration_rate"] = (
        result["customers_affected"] / result["duration_minutes"]
    )

    # Efficiency bins
    result["efficiency_category"] = pd.cut(
        result["restoration_rate"],
        bins=[0, 10, 50, 100, float("inf")],
        labels=["Low", "Medium", "High", "Very High"],
    )

    efficiency_summary = result["efficiency_category"].value_counts()
    logger.info(
        f"Efficiency distribution: {efficiency_summary.to_dict()}"
    )

    return result


def identify_recurring_problem_areas(
    events_df: pd.DataFrame, min_events: int = 5
) -> pd.DataFrame:
    """
    Identify feeders/locations with recurring outages.

    Args:
        events_df: DataFrame with outage events
        min_events: Minimum events to flag as recurring

    Returns:
        DataFrame with problem area analysis
    """
    logger.info(f"Identifying problem areas (>={min_events} events)")

    # Group by feeder
    if "feeder_id" in events_df.columns:
        feeder_analysis = (
            events_df.groupby("feeder_id")
            .agg(
                {
                    "event_id": "count",
                    "duration_minutes": ["mean", "sum"],
                    "customers_affected": ["sum", "mean"],
                }
            )
            .round(2)
        )
        feeder_analysis.columns = [
            "_".join(col).strip("_") for col in feeder_analysis.columns
        ]

        # Flag recurring problems
        feeder_analysis["is_recurring_problem"] = (
            feeder_analysis["event_id_count"] >= min_events
        )

        problem_areas = feeder_analysis[
            feeder_analysis["is_recurring_problem"]
        ]
        logger.info(
            f"Identified {len(problem_areas)} recurring problem feeders"
        )

        return feeder_analysis.reset_index()
    else:
        logger.warning("No feeder_id column available")
        return pd.DataFrame()


def calculate_cost_benefit_priorities(
    kpi_df: pd.DataFrame, cens_df: pd.DataFrame, investment_cost: float = 100000
) -> pd.DataFrame:
    """
    Calculate cost-benefit priorities for improvement investments.

    Args:
        kpi_df: DataFrame with feeder KPIs
        cens_df: DataFrame with CENS by feeder
        investment_cost: Assumed cost per feeder upgrade

    Returns:
        DataFrame with ROI analysis
    """
    logger.info("Calculating investment priorities")

    # Merge KPIs and CENS
    analysis = kpi_df.merge(cens_df, on="feeder_id", how="inner")

    # Assume 30% improvement potential for CENS
    analysis["potential_cens_savings"] = analysis["cens_usd"] * 0.30

    # Simple ROI
    analysis["roi"] = (
        (analysis["potential_cens_savings"] - investment_cost)
        / investment_cost
        * 100
    )

    # Payback period (years)
    analysis["payback_years"] = investment_cost / (
        analysis["potential_cens_savings"] + 1e-9
    )

    # Priority score
    analysis["investment_priority"] = (
        analysis["roi"] * 0.5 + (1 / (analysis["payback_years"] + 0.1)) * 50
    )

    top_investments = analysis.nlargest(10, "investment_priority")
    logger.info(
        f"Top 10 investment opportunities avg ROI: {top_investments['roi'].mean():.1f}%"
    )

    return analysis


def generate_actionable_insights(
    events_df: pd.DataFrame,
    kpi_df: pd.DataFrame,
    cens_df: pd.DataFrame,
) -> Dict:
    """
    Generate comprehensive actionable insights.

    Args:
        events_df: Outage events
        kpi_df: Feeder KPIs
        cens_df: CENS data

    Returns:
        Dictionary of actionable insights
    """
    logger.info("Generating actionable insights")

    insights = {}

    # Pattern analysis
    insights["patterns"] = analyze_outage_patterns(events_df)

    # Reliability clusters
    clustered = identify_reliability_clusters(kpi_df)
    poor_performers = clustered[
        clustered["reliability_label"] == "Poor"
    ]
    insights["poor_performers"] = {
        "count": len(poor_performers),
        "feeders": poor_performers["feeder_id"].tolist()[:10],
        "avg_saidi": float(poor_performers["saidi_minutes"].mean()),
    }

    # Improvement potential
    improvement = calculate_improvement_potential(kpi_df)
    top_opportunities = improvement.nlargest(10, "improvement_priority")
    insights["top_improvement_opportunities"] = {
        "feeders": top_opportunities["feeder_id"].tolist(),
        "avg_potential_pct": float(
            top_opportunities["improvement_priority"].mean()
        ),
    }

    # Recurring problems
    recurring = identify_recurring_problem_areas(events_df)
    if not recurring.empty:
        problem_feeders = recurring[recurring["is_recurring_problem"]]
        insights["recurring_problems"] = {
            "count": len(problem_feeders),
            "feeders": problem_feeders["feeder_id"].tolist()[:10],
        }

    # Cost-benefit priorities
    priorities = calculate_cost_benefit_priorities(kpi_df, cens_df)
    top_roi = priorities.nlargest(5, "roi")
    insights["investment_priorities"] = {
        "top_5_feeders": top_roi["feeder_id"].tolist(),
        "avg_roi_pct": float(top_roi["roi"].mean()),
        "total_potential_savings": float(
            top_roi["potential_cens_savings"].sum()
        ),
    }

    logger.info("Generated comprehensive actionable insights")
    return insights
