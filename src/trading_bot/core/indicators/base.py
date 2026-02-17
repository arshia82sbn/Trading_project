from abc import ABC, abstractmethod

import pandas as pd


class Indicator(ABC):
    """Abstract base class for all technical indicators."""

    @abstractmethod
    def calculate(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates the indicator values and adds them to the DataFrame.

        Args:
            df: DataFrame containing market data.

        Returns:
            pd.DataFrame: Updated DataFrame with indicator values.
        """
        pass
