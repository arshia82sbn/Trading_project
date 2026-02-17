import numpy as np
import pandas as pd
import pytest

from trading_bot.core.indicators.macd import MACD
from trading_bot.core.indicators.moving_average import MovingAverage
from trading_bot.core.indicators.stochastic import Stochastic


@pytest.fixture
def sample_data():
    dates = pd.date_range(start="2023-01-01", periods=100, freq="min")
    return pd.DataFrame({
        'Time': dates,
        'Open': np.random.randn(100).cumsum() + 100,
        'High': np.random.randn(100).cumsum() + 102,
        'Low': np.random.randn(100).cumsum() + 98,
        'Close': np.random.randn(100).cumsum() + 100,
        'Volume': np.random.randint(100, 1000, 100)
    })

def test_moving_average(sample_data):
    ma = MovingAverage(period=10)
    df = ma.calculate(sample_data)
    assert 'MA 10' in df.columns
    assert not df['MA 10'].iloc[10:].isna().any()

def test_macd(sample_data):
    macd = MACD(12, 26, 9)
    df = macd.calculate(sample_data)
    assert 'MACD' in df.columns
    assert 'MACD_signal' in df.columns
    assert 'MACD_Histogram' in df.columns

def test_stochastic(sample_data):
    stoch = Stochastic(14, 3, 3)
    df = stoch.calculate(sample_data)
    assert 'Stochastic %K' in df.columns
    assert 'Stochastic %D' in df.columns
