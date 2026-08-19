"""Data preparation stages for the analysis pipeline."""

from pipeline.cleaning import clean_history_data
from pipeline.transformation import transform_history_data


def prepare_history_data(data):
    """Run the deterministic cleaning and transformation stages."""
    return transform_history_data(clean_history_data(data))


__all__ = ["clean_history_data", "prepare_history_data", "transform_history_data"]