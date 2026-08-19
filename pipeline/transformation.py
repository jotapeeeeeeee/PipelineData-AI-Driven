"""Feature derivation for historical indicator data."""

from __future__ import annotations

import pandas as pd


def transform_history_data(data: pd.DataFrame, rolling_window: int = 3) -> pd.DataFrame:
    """Add trend, percentage-change, rolling mean, and z-score features."""
    if rolling_window < 1:
        raise ValueError("rolling_window must be greater than zero")
    if not {"year", "value"}.issubset(data.columns):
        raise ValueError("data must contain year and value columns")

    transformed = data.copy()
    transformed["value_change"] = transformed["value"].diff()
    transformed["value_change_pct"] = transformed["value"].pct_change(fill_method=None) * 100
    transformed["rolling_mean"] = transformed["value"].rolling(rolling_window, min_periods=1).mean()
    mean = transformed["value"].mean()
    std = transformed["value"].std(ddof=0)
    transformed["value_zscore"] = 0.0 if std == 0 else (transformed["value"] - mean) / std
    return transformed