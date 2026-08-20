"""Anomaly detection for historical indicator values."""

from __future__ import annotations

import pandas as pd


def detect_anomalies(
    data: pd.DataFrame,
    *,
    zscore_threshold: float = 3.0,
    iqr_multiplier: float = 1.5,
) -> pd.DataFrame:
    """Mark rows that are anomalous by z-score or IQR."""
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame")
    if "value" not in data.columns:
        raise ValueError("data must contain a value column")
    if zscore_threshold <= 0:
        raise ValueError("zscore_threshold must be greater than zero")
    if iqr_multiplier < 0:
        raise ValueError("iqr_multiplier must not be negative")

    result = data.copy()
    values = pd.to_numeric(result["value"], errors="coerce")
    mean = values.mean()
    std = values.std(ddof=0)
    result["is_zscore_anomaly"] = (
        False if pd.isna(std) or std == 0 else ((values - mean).abs() / std) > zscore_threshold
    )

    first_quartile = values.quantile(0.25)
    third_quartile = values.quantile(0.75)
    interquartile_range = third_quartile - first_quartile
    lower_bound = first_quartile - iqr_multiplier * interquartile_range
    upper_bound = third_quartile + iqr_multiplier * interquartile_range
    result["is_iqr_anomaly"] = (values < lower_bound) | (values > upper_bound)
    result["is_anomaly"] = result[["is_zscore_anomaly", "is_iqr_anomaly"]].any(axis=1)
    return result