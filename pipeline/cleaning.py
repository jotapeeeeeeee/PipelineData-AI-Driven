"""Cleaning and schema validation for historical indicator data."""

from __future__ import annotations

import pandas as pd


class DataSchemaError(ValueError):
    """Raised when API data does not match the expected history schema."""


REQUIRED_COLUMNS = {"year", "value"}


def clean_history_data(data: pd.DataFrame) -> pd.DataFrame:
    """Return validated, numeric, sorted history rows.

    Invalid rows are removed only when their required fields are null or
    non-numeric. A missing required column is treated as a schema error.
    """
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame")

    cleaned = data.copy()
    cleaned.columns = [str(column).strip().lower() for column in cleaned.columns]
    missing = REQUIRED_COLUMNS - set(cleaned.columns)
    if missing:
        names = ", ".join(sorted(missing))
        raise DataSchemaError(f"missing required columns: {names}")

    cleaned["year"] = pd.to_numeric(cleaned["year"], errors="coerce")
    cleaned["value"] = pd.to_numeric(cleaned["value"], errors="coerce")
    cleaned = cleaned.dropna(subset=sorted(REQUIRED_COLUMNS))
    cleaned = cleaned.drop_duplicates(subset=["year"], keep="last")
    cleaned["year"] = cleaned["year"].astype("int64")
    return cleaned.sort_values("year").reset_index(drop=True)