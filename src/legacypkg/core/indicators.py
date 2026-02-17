import pandas as pd


def calculate_moving_averages(df: pd.DataFrame, period: int) -> pd.DataFrame:
    """Calculates the Simple Moving Average (SMA) for a given period.

    Args:
        df: DataFrame containing the 'Close' column.
        period: The window size for the moving average.

    Returns:
        DataFrame with an additional 'MA <period>' column.
    """
    df[f"MA {period}"] = df["Close"].rolling(window=period).mean()
    return df


def calculate_macd(df: pd.DataFrame, short_period: int, long_period: int, signal_period: int) -> pd.DataFrame:
    """Calculates the MACD, signal line, and histogram.

    Args:
        df: DataFrame containing the 'Close' column.
        short_period: Fast EMA period.
        long_period: Slow EMA period.
        signal_period: Signal line EMA period.

    Returns:
        DataFrame with 'MACD', 'MACD_signal', and 'MACD_Histogram' columns.
    """
    ema_short = df["Close"].ewm(span=short_period, adjust=False).mean()
    ema_long = df["Close"].ewm(span=long_period, adjust=False).mean()

    df["MACD"] = ema_short - ema_long
    df["MACD_signal"] = df["MACD"].ewm(span=signal_period, adjust=False).mean()
    df["MACD_Histogram"] = df["MACD"] - df["MACD_signal"]

    return df


def calculate_stochastic(df: pd.DataFrame, k_period: int, d_period: int, smoothing_factor: int) -> pd.DataFrame:
    """Calculates the Stochastic Oscillator (%K and %D).

    Args:
        df: DataFrame containing 'High', 'Low', and 'Close' columns.
        k_period: Period for %K.
        d_period: Period for %D.
        smoothing_factor: Smoothing factor for %K.

    Returns:
        DataFrame with 'Stochastic %K', 'Stochastic %K_smooth', and 'Stochastic %D' columns.
    """
    low_min = df["Low"].rolling(window=k_period).min()
    high_max = df["High"].rolling(window=k_period).max()

    df["Stochastic %K"] = ((df["Close"] - low_min) / (high_max - low_min)) * 100
    df["Stochastic %K_smooth"] = df["Stochastic %K"].rolling(window=smoothing_factor).mean()
    df["Stochastic %D"] = df["Stochastic %K_smooth"].rolling(window=d_period).mean()

    return df
