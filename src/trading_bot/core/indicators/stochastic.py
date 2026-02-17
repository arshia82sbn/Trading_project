import pandas as pd

from .base import Indicator


class Stochastic(Indicator):
    """Stochastic Oscillator indicator."""

    def __init__(self, k_period: int = 14, d_period: int = 3, smoothing_factor: int = 3):
        self.k_period = k_period
        self.d_period = d_period
        self.smoothing_factor = smoothing_factor

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        low_min = df['Low'].rolling(window=self.k_period).min()
        high_max = df['High'].rolling(window=self.k_period).max()

        df['Stochastic %K'] = ((df['Close'] - low_min) / (high_max - low_min)) * 100
        df['Stochastic %K_smooth'] = df['Stochastic %K'].rolling(window=self.smoothing_factor).mean()
        df['Stochastic %D'] = df['Stochastic %K_smooth'].rolling(window=self.d_period).mean()
        return df
