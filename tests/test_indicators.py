import pandas as pd
import pytest

from legacypkg.core.indicators import calculate_macd, calculate_moving_averages, calculate_stochastic


@pytest.fixture
def sample_df():
    data = {
        "Close": [10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0],
        "High": [11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0, 20.0],
        "Low": [9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0],
    }
    return pd.DataFrame(data)


def test_calculate_moving_averages(sample_df):
    period = 3
    result = calculate_moving_averages(sample_df.copy(), period)
    assert f"MA {period}" in result.columns
    assert pd.isna(result[f"MA {period}"].iloc[0])
    assert result[f"MA {period}"].iloc[2] == pytest.approx(11.0)


def test_calculate_macd(sample_df):
    result = calculate_macd(sample_df.copy(), 2, 4, 2)
    assert "MACD" in result.columns
    assert "MACD_signal" in result.columns
    assert "MACD_Histogram" in result.columns


def test_calculate_stochastic(sample_df):
    result = calculate_stochastic(sample_df.copy(), 5, 3, 3)
    assert "Stochastic %K" in result.columns
    assert "Stochastic %K_smooth" in result.columns
    assert "Stochastic %D" in result.columns
