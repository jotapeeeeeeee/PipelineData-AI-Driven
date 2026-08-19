"""Client for statisticsoftheworld history data."""

from __future__ import annotations

import os
from typing import Any

import pandas as pd
import requests

from rate_limiter import DailyRateLimiter


class ExternalAPIError(RuntimeError):
    """Raised when the external API cannot provide usable data."""


class RateLimitExceeded(ExternalAPIError):
    """Raised when the configured daily request budget is exhausted."""


def fetch_data_from_api(
    indicator: str,
    country: str,
    *,
    api_key: str | None = None,
    base_url: str | None = None,
    session: requests.Session | Any = requests,
    limiter: DailyRateLimiter | None = None,
    timeout: float = 15.0,
) -> pd.DataFrame:
    """Fetch history data and return it as a DataFrame.

    ``session`` and ``base_url`` are injectable so this function can be tested
    without network access.
    """
    if not indicator or not country:
        raise ValueError("indicator and country are required")
    if limiter is not None and not limiter.allow():
        raise RateLimitExceeded("daily API request limit exceeded")

    url = (base_url or os.getenv(
        "SOTW_API_URL", "https://statisticsoftheworld.com/api/v2/history"
    )).rstrip("/")
    token = api_key if api_key is not None else os.getenv("SOTW_API_KEY", "")
    headers = {"X-API-Key": token} if token else {}

    try:
        response = session.get(
            url,
            params={"indicator": indicator, "country": country},
            headers=headers,
            timeout=timeout,
        )
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError, TypeError) as exc:
        raise ExternalAPIError(f"could not fetch API data: {exc}") from exc

    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        raise ExternalAPIError("API response does not contain a data list")
    return pd.DataFrame(rows)