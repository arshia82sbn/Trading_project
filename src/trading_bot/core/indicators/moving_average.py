from typing import Optional

import pandas as pd

from .base import Indicator


class MovingAverage(Indicator):
    """Simple Moving Average indicator."""

    def __init__(self, period: int, column_name: Optional[str] = None):
        self.period = period
        self.column_name = column_name or f"MA {period}"

    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        df[self.column_name] = df['Close'].rolling(window=self.period).mean()
        return df
