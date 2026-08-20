"""Data preparation stages for the analysis pipeline."""

from pipeline.anomalies import detect_anomalies
from pipeline.cleaning import clean_history_data
from pipeline.reporting import generate_reports
from pipeline.transformation import transform_history_data


def prepare_history_data(data):
    """Run the deterministic cleaning and transformation stages."""
    return transform_history_data(clean_history_data(data))


__all__ = [
    "clean_history_data",
    "detect_anomalies",
    "generate_reports",
    "prepare_history_data",
    "transform_history_data",
]