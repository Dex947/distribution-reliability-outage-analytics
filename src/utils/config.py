"""Configuration management utilities."""

from pathlib import Path
from typing import Any, Dict
import yaml


class Config:
    """Configuration loader and accessor."""

    def __init__(self, config_path: str | Path = "config/config.yaml"):
        """
        Initialize configuration from YAML file.

        Args:
            config_path: Path to configuration YAML file
        """
        self.config_path = Path(config_path)
        self._config: Dict[str, Any] = {}
        self._load()

    def _load(self) -> None:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")

        with open(self.config_path, "r") as f:
            self._config = yaml.safe_load(f)

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-separated key path.

        Args:
            key: Dot-separated key path (e.g., 'kpi.voll.default')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def __getitem__(self, key: str) -> Any:
        """Get configuration section by key."""
        return self._config[key]

    def all(self) -> Dict[str, Any]:
        """Return entire configuration dictionary."""
        return self._config


# Singleton instance
_config_instance: Config | None = None


def get_config(config_path: str | Path = "config/config.yaml") -> Config:
    """
    Get singleton configuration instance.

    Args:
        config_path: Path to configuration YAML file

    Returns:
        Config instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = Config(config_path)
    return _config_instance
