import pandas as pd


def load_csv_data(filepath: str) -> pd.DataFrame:
    """Loads trading data from a CSV file.

    Args:
        filepath: Path to the CSV file.

    Returns:
        DataFrame with 'Time' converted to datetime objects.
    """
    df = pd.read_csv(filepath)
    df["Time"] = pd.to_datetime(df["Time"])
    return df
