"""
test_data_loader.py
-------------------
Unit tests for the data loading and preprocessing utilities.

Run with: pytest tests/ -v
"""

import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from io import StringIO
from unittest.mock import patch, MagicMock

# Import module under test
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_loader import (
    compute_log_returns,
    dataset_summary,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_price_df():
    """Create a minimal price DataFrame for testing."""
    dates = pd.date_range(start="2020-01-01", periods=10, freq="D")
    prices = [50.0, 51.5, 49.0, 52.0, 53.5, 51.0, 54.0, 55.5, 53.0, 56.0]
    df = pd.DataFrame({"Price": prices}, index=dates)
    df.index.name = "Date"
    return df


# ---------------------------------------------------------------------------
# Tests: compute_log_returns
# ---------------------------------------------------------------------------

class TestComputeLogReturns:

    def test_returns_dataframe(self, sample_price_df):
        """Output should be a DataFrame."""
        result = compute_log_returns(sample_price_df)
        assert isinstance(result, pd.DataFrame)

    def test_log_return_column_exists(self, sample_price_df):
        """LogReturn column should be present."""
        result = compute_log_returns(sample_price_df)
        assert "LogReturn" in result.columns

    def test_no_nan_in_returns(self, sample_price_df):
        """No NaN values should remain after dropping first row."""
        result = compute_log_returns(sample_price_df)
        assert result["LogReturn"].isna().sum() == 0

    def test_length_reduced_by_one(self, sample_price_df):
        """Result should have one fewer row than input (first diff is NaN)."""
        result = compute_log_returns(sample_price_df)
        assert len(result) == len(sample_price_df) - 1

    def test_correct_calculation(self, sample_price_df):
        """Verify the first log return is correctly computed."""
        result = compute_log_returns(sample_price_df)
        expected = np.log(51.5) - np.log(50.0)
        assert abs(result["LogReturn"].iloc[0] - expected) < 1e-10

    def test_original_df_unchanged(self, sample_price_df):
        """Function should not mutate the input DataFrame."""
        original_len = len(sample_price_df)
        _ = compute_log_returns(sample_price_df)
        assert len(sample_price_df) == original_len


# ---------------------------------------------------------------------------
# Tests: dataset_summary
# ---------------------------------------------------------------------------

class TestDatasetSummary:

    def test_returns_dict(self, sample_price_df):
        result = dataset_summary(sample_price_df)
        assert isinstance(result, dict)

    def test_required_keys(self, sample_price_df):
        result = dataset_summary(sample_price_df)
        expected_keys = {"start_date", "end_date", "n_observations",
                         "mean_price", "min_price", "max_price", "missing_values"}
        assert expected_keys == set(result.keys())

    def test_n_observations_correct(self, sample_price_df):
        result = dataset_summary(sample_price_df)
        assert result["n_observations"] == 10

    def test_min_max_correct(self, sample_price_df):
        result = dataset_summary(sample_price_df)
        assert result["min_price"] == 49.0
        assert result["max_price"] == 56.0

    def test_no_missing_values(self, sample_price_df):
        result = dataset_summary(sample_price_df)
        assert result["missing_values"] == 0

    def test_with_missing_values(self, sample_price_df):
        """Missing values should be counted correctly."""
        df_with_nan = sample_price_df.copy()
        df_with_nan.loc[df_with_nan.index[2], "Price"] = np.nan
        result = dataset_summary(df_with_nan)
        assert result["missing_values"] == 1
