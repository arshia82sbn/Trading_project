import pandas as pd
import pytest

from trading_bot.core.engine import TradingEngine
from trading_bot.models.config import MovingAverageConfig, TradingConfig


@pytest.fixture
def engine_config():
    return TradingConfig(
        balance=1000.0, leverage=1.0, risk=0.01, rr=2.0, stoploss=50.0, month=1,
        moving_average1=MovingAverageConfig(period=10),
        moving_average2=MovingAverageConfig(period=20)
    )

def test_signal_generation(engine_config):
    engine = TradingEngine(engine_config)
    df = pd.DataFrame({
        'Time': pd.date_range(start="2023-01-01", periods=50, freq="min"),
        'Close': [100 + i if i < 25 else 150 - i for i in range(50)]
    })
    # Add MAs manually for testing engine logic
    df['MA 10'] = df['Close'].rolling(10).mean()
    df['MA 20'] = df['Close'].rolling(20).mean()

    df_signals = engine.generate_signals(df)
    assert 'MA_Signal' in df_signals.columns
