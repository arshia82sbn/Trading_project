import pandas as pd

from .base import Indicator


class MACD(Indicator):
    """Moving Average Convergence Divergence indicator."""

    def __init__(self, short_period: int = 12, long_period: int = 26, signal_period: int = 9):
        self.short_period = short_period
        self.long_period = long_period
        self.signal_period = signal_period

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        ema_short = df['Close'].ewm(span=self.short_period, adjust=False).mean()
        ema_long = df['Close'].ewm(span=self.long_period, adjust=False).mean()

        df['MACD'] = ema_short - ema_long
        df['MACD_signal'] = df['MACD'].ewm(span=self.signal_period, adjust=False).mean()
        df['MACD_Histogram'] = df['MACD'] - df['MACD_signal']

        return df
