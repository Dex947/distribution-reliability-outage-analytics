"""Data ingestion from various sources."""

import hashlib
from pathlib import Path
from typing import Optional
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

from ..utils import get_config, get_logger, save_checksum, write_data

logger = get_logger(__name__)


class DataSourceFetcher:
    """Base class for data source fetchers."""

    def __init__(self, source_name: str):
        """
        Initialize data source fetcher.

        Args:
            source_name: Name of the data source
        """
        self.source_name = source_name
        self.config = get_config()
        self.raw_dir = Path(self.config.get("data.raw_dir", "data/raw"))
        self.raw_dir.mkdir(parents=True, exist_ok=True)

    def fetch(self, url: str, output_path: Optional[Path] = None) -> Path:
        """
        Fetch data from URL.

        Args:
            url: URL to fetch from
            output_path: Path to save file (auto-generated if None)

        Returns:
            Path to downloaded file
        """
        if output_path is None:
            filename = url.split("/")[-1] or "data.csv"
            output_path = self.raw_dir / self.source_name / filename

        output_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info(f"Fetching data from {url}")

        response = requests.get(url, timeout=60)
        response.raise_for_status()

        with open(output_path, "wb") as f:
            f.write(response.content)

        logger.info(f"Downloaded {len(response.content)} bytes to {output_path}")

        # Save checksum
        save_checksum(output_path)

        return output_path

    def validate_schema(self, df: pd.DataFrame) -> bool:
        """
        Validate DataFrame schema.

        Args:
            df: DataFrame to validate

        Returns:
            True if schema is valid
        """
        expected_columns = self.config.get("data.expected_columns", [])

        if not expected_columns:
            logger.warning("No expected columns configured for validation")
            return True

        missing_cols = set(expected_columns) - set(df.columns)

        if missing_cols:
            logger.error(f"Schema validation failed. Missing columns: {missing_cols}")
            return False

        logger.info("Schema validation passed")
        return True


class EIA861Fetcher(DataSourceFetcher):
    """Fetcher for EIA Form 861 reliability data."""

    def __init__(self):
        """Initialize EIA 861 fetcher."""
        super().__init__("eia_861")
        self.base_url = self.config.get("data.sources.eia_861.url", "https://www.eia.gov/electricity/data/eia861/")

    def fetch_reliability_data(self, year: int) -> pd.DataFrame:
        """
        Fetch EIA 861 reliability data for a specific year.

        Args:
            year: Year to fetch data for

        Returns:
            DataFrame with reliability data
        """
        logger.info(f"Fetching EIA 861 reliability data for {year}")

        # Note: This is a placeholder implementation
        # Actual implementation would need to:
        # 1. Navigate to the correct year's data page
        # 2. Download the ZIP file
        # 3. Extract the reliability worksheet
        # 4. Parse the Excel file

        # For now, return empty DataFrame with expected schema
        logger.warning("EIA 861 fetcher not fully implemented. Returning empty DataFrame.")

        return pd.DataFrame(
            columns=[
                "utility_name",
                "state",
                "year",
                "saidi_with_major_events",
                "saidi_without_major_events",
                "saifi_with_major_events",
                "saifi_without_major_events",
                "caidi",
                "customers",
            ]
        )

    def list_available_years(self) -> list[int]:
        """
        List available years of data.

        Returns:
            List of available years
        """
        # This would scrape the EIA website to find available years
        # Placeholder implementation
        current_year = pd.Timestamp.now().year
        return list(range(2013, current_year))


class NOAAWeatherFetcher(DataSourceFetcher):
    """Fetcher for NOAA weather data."""

    def __init__(self):
        """Initialize NOAA weather fetcher."""
        super().__init__("noaa")

    def fetch_daily_weather(
        self,
        station_id: str,
        start_date: str,
        end_date: str,
        variables: Optional[list[str]] = None,
    ) -> pd.DataFrame:
        """
        Fetch daily weather data from NOAA.

        Args:
            station_id: NOAA station identifier
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            variables: List of variables to fetch

        Returns:
            DataFrame with weather data
        """
        if variables is None:
            variables = self.config.get("weather.noaa.variables", ["precipitation", "wind_speed"])

        logger.info(f"Fetching NOAA weather data for station {station_id} from {start_date} to {end_date}")

        # Note: This is a placeholder implementation
        # Actual implementation would use NOAA API or web scraping
        # For demonstration, return empty DataFrame

        logger.warning("NOAA fetcher not fully implemented. Returning empty DataFrame.")

        date_range = pd.date_range(start_date, end_date, freq="D")
        return pd.DataFrame(
            {
                "date": date_range,
                "station_id": station_id,
                "precipitation_mm": 0.0,
                "wind_speed_ms": 0.0,
                "gust_speed_ms": 0.0,
                "temperature_c": 0.0,
            }
        )


# Sample data generation removed - use eia861_loader.create_synthetic_events_from_eia() instead
