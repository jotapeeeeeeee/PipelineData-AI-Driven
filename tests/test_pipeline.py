from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock

import pandas as pd
import pytest
import requests

from api_client import ExternalAPIError, RateLimitExceeded, fetch_data_from_api
from pipeline import detect_anomalies, generate_reports, prepare_history_data
from pipeline.cleaning import DataSchemaError, clean_history_data
from rate_limiter import DailyRateLimiter


def test_fetch_sends_parameters_and_api_key():
    session = Mock()
    response = Mock()
    response.json.return_value = {"data": [{"year": 2020, "value": 10}]}
    session.get.return_value = response

    result = fetch_data_from_api(
        "GDP", "USA", api_key="secret", session=session, base_url="https://example.test/history"
    )

    assert isinstance(result, pd.DataFrame)
    session.get.assert_called_once_with(
        "https://example.test/history",
        params={"indicator": "GDP", "country": "USA"},
        headers={"X-API-Key": "secret"},
        timeout=15.0,
    )


def test_fetch_rejects_http_errors():
    session = Mock()
    response = Mock()
    response.raise_for_status.side_effect = requests.HTTPError("401")
    session.get.return_value = response

    with pytest.raises(ExternalAPIError, match="could not fetch API data"):
        fetch_data_from_api("GDP", "USA", session=session)


def test_limiter_resets_on_new_utc_day():
    limiter = DailyRateLimiter(limit=2)
    day_one = datetime(2026, 8, 19, tzinfo=timezone.utc)
    assert limiter.allow(day_one)
    assert limiter.allow(day_one)
    assert not limiter.allow(day_one)
    assert limiter.allow(day_one.replace(day=20))


def test_api_client_raises_distinct_rate_limit_error():
    limiter = DailyRateLimiter(limit=1)
    assert limiter.allow()
    with pytest.raises(RateLimitExceeded):
        fetch_data_from_api("GDP", "USA", limiter=limiter)


def test_clean_and_transform_api_history():
    raw_data = pd.DataFrame(
        [
            {" year ": "2022", " value ": "120"},
            {" year ": "2020", " value ": "100"},
            {" year ": "2021", " value ": None},
            {" year ": "2022", " value ": "125"},
        ]
    )

    result = prepare_history_data(raw_data)

    assert result["year"].tolist() == [2020, 2022]
    assert result["value"].tolist() == [100, 125]
    assert result.loc[result["year"] == 2022, "value_change"].item() == 25
    assert {"rolling_mean", "value_change_pct", "value_zscore"}.issubset(result.columns)


def test_clean_rejects_invalid_schema():
    with pytest.raises(DataSchemaError, match="missing required columns"):
        clean_history_data(pd.DataFrame({"year": [2024]}))


def test_detect_anomalies_marks_iqr_outlier():
    data = pd.DataFrame(
        [
            {"year": 2020, "value": 10},
            {"year": 2021, "value": 11},
            {"year": 2022, "value": 10},
            {"year": 2023, "value": 100},
        ]
    )

    result = detect_anomalies(data)

    assert result["is_anomaly"].tolist() == [False, False, False, True]
    assert result.loc[result["year"] == 2023, "is_iqr_anomaly"].item()


def test_generate_reports_writes_csv_markdown_and_html(tmp_path):
    data = detect_anomalies(
        pd.DataFrame([{"year": 2020, "value": 10}, {"year": 2021, "value": 11}])
    )

    paths = generate_reports(
        data,
        output_dir=tmp_path,
        indicator="GDP/current",
        country="USA",
        summary="Tendencia estable.",
    )

    assert set(paths) == {"csv", "markdown", "html"}
    assert all(pd_path for pd_path in paths.values())
    assert all(Path(path).exists() for path in paths.values())
    assert "Tendencia estable." in (tmp_path / "GDP_current_USA.md").read_text(encoding="utf-8")