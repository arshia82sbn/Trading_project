import os
from typing import Optional

import pandas as pd


class MarketDataRepository:
    """Repository for accessing market data from CSV files."""

    def __init__(self, base_path: str = "gold csv files"):
        self.base_path = base_path

    def load_csv(self, file_path: str) -> pd.DataFrame:
        """
        Loads market data from a CSV file.

        Args:
            file_path: Path to the CSV file.

        Returns:
            pd.DataFrame: DataFrame containing the market data.

        Raises:
            FileNotFoundError: If the CSV file does not exist.
        """
        if not os.path.exists(file_path):
            # Try joining with base_path if it's just a filename
            alt_path = os.path.join(self.base_path, os.path.basename(file_path))
            if os.path.exists(alt_path):
                file_path = alt_path
            else:
                raise FileNotFoundError(f"CSV file not found: {file_path}")

        df = pd.read_csv(file_path)

        # Ensure 'Time' column is converted to datetime
        if 'Time' in df.columns:
            df['Time'] = pd.to_datetime(df['Time'])
        elif 'Date' in df.columns and 'Time' not in df.columns:
            df['Time'] = pd.to_datetime(df['Date'])

        return df

    def get_data_for_period(self, file_path: str, year: int, month: Optional[int] = None) -> pd.DataFrame:
        """
        Loads and filters market data for a specific year and optionally month.

        Args:
            file_path: Path to the CSV file.
            year: Year to filter.
            month: Optional month to filter.

        Returns:
            pd.DataFrame: Filtered DataFrame.
        """
        df = self.load_csv(file_path)

        mask = df['Time'].dt.year == year
        if month is not None:
            mask &= (df['Time'].dt.month == month)

        return df[mask].reset_index(drop=True)
