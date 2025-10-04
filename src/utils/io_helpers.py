"""I/O helper functions for reading and writing data."""

import hashlib
from pathlib import Path
from typing import Any, Dict, Optional

import pandas as pd

from .logging_config import get_logger

logger = get_logger(__name__)


def read_data(
    file_path: str | Path,
    file_format: Optional[str] = None,
    **kwargs: Any,
) -> pd.DataFrame:
    """
    Read data from various file formats.

    Args:
        file_path: Path to data file
        file_format: File format (csv, parquet, excel, json). Auto-detected if None.
        **kwargs: Additional arguments passed to pandas read function

    Returns:
        DataFrame containing data

    Raises:
        ValueError: If file format is unsupported
        FileNotFoundError: If file does not exist
    """
    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if file_format is None:
        file_format = file_path.suffix.lower().lstrip(".")

    logger.info(f"Reading {file_format} file: {file_path}")

    if file_format == "csv":
        return pd.read_csv(file_path, **kwargs)
    elif file_format == "parquet":
        return pd.read_parquet(file_path, **kwargs)
    elif file_format in ["xls", "xlsx"]:
        return pd.read_excel(file_path, **kwargs)
    elif file_format == "json":
        return pd.read_json(file_path, **kwargs)
    else:
        raise ValueError(f"Unsupported file format: {file_format}")


def write_data(
    df: pd.DataFrame,
    file_path: str | Path,
    file_format: Optional[str] = None,
    **kwargs: Any,
) -> None:
    """
    Write DataFrame to various file formats.

    Args:
        df: DataFrame to write
        file_path: Output file path
        file_format: File format (csv, parquet, excel, json). Auto-detected if None.
        **kwargs: Additional arguments passed to pandas write function
    """
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    if file_format is None:
        file_format = file_path.suffix.lower().lstrip(".")

    logger.info(f"Writing {file_format} file: {file_path} ({len(df)} rows)")

    if file_format == "csv":
        df.to_csv(file_path, index=False, **kwargs)
    elif file_format == "parquet":
        df.to_parquet(file_path, index=False, **kwargs)
    elif file_format in ["xls", "xlsx"]:
        df.to_excel(file_path, index=False, **kwargs)
    elif file_format == "json":
        df.to_json(file_path, **kwargs)
    else:
        raise ValueError(f"Unsupported file format: {file_format}")


def calculate_checksum(file_path: str | Path, algorithm: str = "sha256") -> str:
    """
    Calculate checksum of a file.

    Args:
        file_path: Path to file
        algorithm: Hash algorithm (md5, sha1, sha256)

    Returns:
        Hexadecimal checksum string
    """
    file_path = Path(file_path)
    hash_obj = hashlib.new(algorithm)

    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_obj.update(chunk)

    return hash_obj.hexdigest()


def save_checksum(file_path: str | Path, checksum_file: Optional[str | Path] = None) -> None:
    """
    Save file checksum to a .checksum file.

    Args:
        file_path: Path to file
        checksum_file: Path to checksum file. Defaults to {file_path}.sha256
    """
    file_path = Path(file_path)

    if checksum_file is None:
        checksum_file = file_path.with_suffix(file_path.suffix + ".sha256")
    else:
        checksum_file = Path(checksum_file)

    checksum = calculate_checksum(file_path)

    with open(checksum_file, "w") as f:
        f.write(f"{checksum}  {file_path.name}\n")

    logger.debug(f"Saved checksum to {checksum_file}")


def verify_checksum(file_path: str | Path, checksum_file: Optional[str | Path] = None) -> bool:
    """
    Verify file checksum against saved checksum.

    Args:
        file_path: Path to file
        checksum_file: Path to checksum file. Defaults to {file_path}.sha256

    Returns:
        True if checksum matches, False otherwise
    """
    file_path = Path(file_path)

    if checksum_file is None:
        checksum_file = file_path.with_suffix(file_path.suffix + ".sha256")
    else:
        checksum_file = Path(checksum_file)

    if not checksum_file.exists():
        logger.warning(f"Checksum file not found: {checksum_file}")
        return False

    with open(checksum_file, "r") as f:
        saved_checksum = f.read().strip().split()[0]

    current_checksum = calculate_checksum(file_path)

    if saved_checksum == current_checksum:
        logger.debug(f"Checksum verified for {file_path}")
        return True
    else:
        logger.warning(f"Checksum mismatch for {file_path}")
        return False


def get_data_info(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Get summary information about a DataFrame.

    Args:
        df: DataFrame to analyze

    Returns:
        Dictionary with shape, columns, dtypes, missing values, memory usage
    """
    return {
        "shape": df.shape,
        "columns": list(df.columns),
        "dtypes": df.dtypes.to_dict(),
        "missing_values": df.isnull().sum().to_dict(),
        "missing_percent": (df.isnull().sum() / len(df) * 100).to_dict(),
        "memory_usage_mb": df.memory_usage(deep=True).sum() / 1024**2,
    }
