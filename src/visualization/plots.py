"""Visualization functions for reliability KPIs and distributions."""

from pathlib import Path
from typing import List, Optional

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from ..utils import get_config, get_logger

logger = get_logger(__name__)


def setup_plot_style() -> None:
    """Set up matplotlib/seaborn plot style from config."""
    config = get_config()
    style = config.get("visualization.style", "seaborn-v0_8-darkgrid")
    palette = config.get("visualization.color_palette", "Set2")

    try:
        plt.style.use(style)
    except:
        logger.warning(f"Style '{style}' not available, using default")

    sns.set_palette(palette)


def save_figure(fig: plt.Figure, filename: str, output_dir: str = "outputs") -> Path:
    """
    Save figure to file.

    Args:
        fig: Matplotlib figure
        filename: Output filename
        output_dir: Output directory

    Returns:
        Path to saved file
    """
    config = get_config()
    dpi = config.get("visualization.figure_dpi", 300)

    output_path = Path(output_dir) / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig.savefig(output_path, dpi=dpi, bbox_inches="tight")
    logger.info(f"Saved figure to {output_path}")

    return output_path


def plot_kpi_distribution(
    kpi_df: pd.DataFrame,
    kpi_column: str,
    title: Optional[str] = None,
    output_file: Optional[str] = None,
) -> plt.Figure:
    """
    Plot distribution of a KPI (SAIDI, SAIFI, CAIDI).

    Args:
        kpi_df: DataFrame with KPI values
        kpi_column: Column name of KPI to plot
        title: Plot title
        output_file: If provided, save figure to this file

    Returns:
        Matplotlib figure
    """
    setup_plot_style()

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Histogram
    axes[0].hist(kpi_df[kpi_column].dropna(), bins=30, edgecolor="black", alpha=0.7)
    axes[0].set_xlabel(kpi_column.replace("_", " ").title())
    axes[0].set_ylabel("Frequency")
    axes[0].set_title(f"Distribution of {kpi_column.replace('_', ' ').title()}")
    axes[0].axvline(
        kpi_df[kpi_column].mean(),
        color="red",
        linestyle="--",
        label=f"Mean: {kpi_df[kpi_column].mean():.2f}",
    )
    axes[0].legend()

    # Box plot
    axes[1].boxplot(kpi_df[kpi_column].dropna(), vert=True)
    axes[1].set_ylabel(kpi_column.replace("_", " ").title())
    axes[1].set_title(f"Box Plot of {kpi_column.replace('_', ' ').title()}")

    if title:
        fig.suptitle(title, fontsize=16, y=1.02)

    plt.tight_layout()

    if output_file:
        save_figure(fig, output_file)

    return fig


def plot_pareto_worst_feeders(
    kpi_df: pd.DataFrame,
    feeder_col: str = "feeder_id",
    metric_col: str = "saidi_minutes",
    top_n: int = 20,
    output_file: Optional[str] = None,
) -> plt.Figure:
    """
    Create Pareto chart of worst-performing feeders.

    Args:
        kpi_df: DataFrame with feeder KPIs
        feeder_col: Column name for feeder identifier
        metric_col: Metric to analyze
        top_n: Number of top feeders to show
        output_file: If provided, save figure to this file

    Returns:
        Matplotlib figure
    """
    setup_plot_style()

    # Sort and get top N
    top_feeders = kpi_df.nlargest(top_n, metric_col)

    # Calculate cumulative percentage
    total = top_feeders[metric_col].sum()
    top_feeders = top_feeders.copy()
    top_feeders["cumulative_pct"] = top_feeders[metric_col].cumsum() / total * 100

    # Create figure
    fig, ax1 = plt.subplots(figsize=(14, 6))

    # Bar chart
    x_pos = range(len(top_feeders))
    ax1.bar(x_pos, top_feeders[metric_col], alpha=0.7, label=metric_col.replace("_", " ").title())
    ax1.set_xlabel("Feeder")
    ax1.set_ylabel(metric_col.replace("_", " ").title(), color="blue")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(top_feeders[feeder_col], rotation=45, ha="right")
    ax1.tick_params(axis="y", labelcolor="blue")

    # Cumulative percentage line
    ax2 = ax1.twinx()
    ax2.plot(x_pos, top_feeders["cumulative_pct"], color="red", marker="o", label="Cumulative %")
    ax2.set_ylabel("Cumulative Percentage", color="red")
    ax2.tick_params(axis="y", labelcolor="red")
    ax2.axhline(80, color="gray", linestyle="--", alpha=0.5, label="80%")
    ax2.set_ylim(0, 105)

    # Title and legend
    ax1.set_title(f"Pareto Chart: Top {top_n} Feeders by {metric_col.replace('_', ' ').title()}")
    ax1.legend(loc="upper left")
    ax2.legend(loc="upper right")

    plt.tight_layout()

    if output_file:
        save_figure(fig, output_file)

    return fig


def plot_weather_correlation(
    correlation_df: pd.DataFrame, output_file: Optional[str] = None
) -> plt.Figure:
    """
    Plot weather correlation heatmap.

    Args:
        correlation_df: DataFrame with correlation results
        output_file: If provided, save figure to this file

    Returns:
        Matplotlib figure
    """
    setup_plot_style()

    # Pivot for heatmap
    corr_matrix = correlation_df.pivot(
        index="outage_metric", columns="weather_variable", values="pearson_correlation"
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".3f",
        cmap="coolwarm",
        center=0,
        vmin=-1,
        vmax=1,
        ax=ax,
        cbar_kws={"label": "Pearson Correlation"},
    )

    ax.set_title("Outage Metrics vs. Weather Variables Correlation")
    ax.set_xlabel("Weather Variable")
    ax.set_ylabel("Outage Metric")

    plt.tight_layout()

    if output_file:
        save_figure(fig, output_file)

    return fig


def plot_temporal_patterns(
    temporal_df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: Optional[str] = None,
    output_file: Optional[str] = None,
) -> plt.Figure:
    """
    Plot temporal patterns (hourly, daily, seasonal).

    Args:
        temporal_df: DataFrame with temporal aggregated data
        x_col: X-axis column (e.g., 'hour', 'season')
        y_col: Y-axis column (e.g., 'count', 'avg_duration_minutes')
        title: Plot title
        output_file: If provided, save figure to this file

    Returns:
        Matplotlib figure
    """
    setup_plot_style()

    fig, ax = plt.subplots(figsize=(12, 6))

    ax.bar(temporal_df[x_col], temporal_df[y_col], alpha=0.7, edgecolor="black")
    ax.set_xlabel(x_col.replace("_", " ").title())
    ax.set_ylabel(y_col.replace("_", " ").title())

    if title:
        ax.set_title(title)
    else:
        ax.set_title(f"{y_col.replace('_', ' ').title()} by {x_col.replace('_', ' ').title()}")

    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()

    if output_file:
        save_figure(fig, output_file)

    return fig


def plot_monthly_trends(
    monthly_df: pd.DataFrame,
    metric_cols: List[str],
    date_col: str = "year_month",
    output_file: Optional[str] = None,
) -> plt.Figure:
    """
    Plot monthly trends for multiple metrics.

    Args:
        monthly_df: DataFrame with monthly aggregated data
        metric_cols: List of metric columns to plot
        date_col: Date column name
        output_file: If provided, save figure to this file

    Returns:
        Matplotlib figure
    """
    setup_plot_style()

    fig, axes = plt.subplots(len(metric_cols), 1, figsize=(14, 4 * len(metric_cols)))

    if len(metric_cols) == 1:
        axes = [axes]

    for i, metric in enumerate(metric_cols):
        if metric not in monthly_df.columns:
            logger.warning(f"Metric column not found: {metric}")
            continue

        axes[i].plot(monthly_df[date_col], monthly_df[metric], marker="o", linewidth=2)
        axes[i].set_xlabel("Month")
        axes[i].set_ylabel(metric.replace("_", " ").title())
        axes[i].set_title(f"Monthly Trend: {metric.replace('_', ' ').title()}")
        axes[i].grid(True, alpha=0.3)
        axes[i].tick_params(axis="x", rotation=45)

    plt.tight_layout()

    if output_file:
        save_figure(fig, output_file)

    return fig


def plot_duration_histogram(
    events_df: pd.DataFrame,
    duration_col: str = "duration_minutes",
    bins: int = 50,
    log_scale: bool = True,
    output_file: Optional[str] = None,
) -> plt.Figure:
    """
    Plot time-to-restore histogram.

    Args:
        events_df: DataFrame with event durations
        duration_col: Column name for duration
        bins: Number of histogram bins
        log_scale: Use log scale for x-axis
        output_file: If provided, save figure to this file

    Returns:
        Matplotlib figure
    """
    setup_plot_style()

    fig, ax = plt.subplots(figsize=(12, 6))

    durations = events_df[duration_col].dropna()

    ax.hist(durations, bins=bins, edgecolor="black", alpha=0.7)
    ax.set_xlabel("Duration (minutes)")
    ax.set_ylabel("Frequency")
    ax.set_title("Time to Restore Distribution")

    if log_scale:
        ax.set_xscale("log")

    # Add percentile lines
    percentiles = [50, 90, 95, 99]
    colors = ["green", "orange", "red", "darkred"]

    for p, color in zip(percentiles, colors):
        value = durations.quantile(p / 100)
        ax.axvline(value, color=color, linestyle="--", label=f"P{p}: {value:.1f} min")

    ax.legend()
    plt.tight_layout()

    if output_file:
        save_figure(fig, output_file)

    return fig


def plot_cens_sensitivity(
    sensitivity_df: pd.DataFrame, output_file: Optional[str] = None
) -> plt.Figure:
    """
    Plot CENS sensitivity to VOLL.

    Args:
        sensitivity_df: DataFrame with CENS for different VOLL values
        output_file: If provided, save figure to this file

    Returns:
        Matplotlib figure
    """
    setup_plot_style()

    fig, ax = plt.subplots(figsize=(12, 6))

    # Aggregate by VOLL
    cens_by_voll = sensitivity_df.groupby("voll")["cens_usd"].sum().reset_index()

    ax.plot(cens_by_voll["voll"], cens_by_voll["cens_usd"], marker="o", linewidth=2)
    ax.set_xlabel("VOLL ($/kWh)")
    ax.set_ylabel("Total CENS ($)")
    ax.set_title("CENS Sensitivity to Value of Lost Load (VOLL)")
    ax.grid(True, alpha=0.3)

    # Format y-axis as currency
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f"${x:,.0f}"))

    plt.tight_layout()

    if output_file:
        save_figure(fig, output_file)

    return fig
