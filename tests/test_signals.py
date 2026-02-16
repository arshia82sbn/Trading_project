import pandas as pd
import pytest
from datetime import datetime
from legacypkg.core.signals import generate_signals, pips_to_double
from legacypkg.models.data_models import AnalysisParams


def test_pips_to_double():
    assert pips_to_double("EURUSD", 10) == pytest.approx(0.001)
    assert pips_to_double("USDJPY", 10) == pytest.approx(0.1)
    assert pips_to_double("UNKNOWN", 10) == 0.0


def test_generate_signals():
    # Create a dummy dataframe with some MA cross
    dates = pd.date_range(start="2023-01-01", periods=10, freq="min")
    df = pd.DataFrame(
        {
            "Time": dates,
            "Close": [10, 11, 10, 11, 12, 11, 10, 9, 10, 11],
            "MA 5": [10, 10.2, 10.3, 10.5, 10.8, 11, 11.2, 11, 10.5, 10.2],
            "MA 2": [10, 10.5, 10.5, 10.5, 11.5, 11.5, 10.5, 9.5, 9.5, 10.5],
        }
    )

    params = AnalysisParams(
        balance=1000,
        leverage=1,
        risk=1,
        rr=2,
        stoploss=50,
        month=1,
        moving_average1=2,
        moving_average2=5,
    )

    result = generate_signals(df, 2023, 1, params)
    assert "MA_Signal" in result.columns
    # Check if we have some signals (1 or -1)
    assert any(result["MA_Signal"] != 0)
