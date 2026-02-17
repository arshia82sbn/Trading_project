import pandas as pd

from legacypkg.models.data_models import SYMBOL_INFO, AnalysisParams


def pips_to_double(symbol: str, pips: float) -> float:
    """Converts pips to a double value based on symbol digits.

    Args:
        symbol: The trading symbol (e.g., 'EURUSD').
        pips: The number of pips.

    Returns:
        The double value equivalent of the pips.
    """
    symbol_data = SYMBOL_INFO.get(symbol)
    if not symbol_data:
        return 0.0

    digits = symbol_data.digits
    if digits in (3, 5):
        pips = pips * 10
    point = symbol_data.point
    return pips * point


def generate_signals(df_org: pd.DataFrame, year: int, month: int, analysis_params: AnalysisParams) -> pd.DataFrame:
    """Generates trading signals based on indicators and analysis parameters.

    Args:
        df_org: The original DataFrame with indicators calculated.
        year: The year to filter for.
        month: The month to filter for.
        analysis_params: Configuration for indicators and signals.

    Returns:
        DataFrame containing only the filtered period with signal columns.
    """
    df_year = df_org[df_org["Time"].dt.year == year].copy()
    df_month = df_year[df_year["Time"].dt.month == month].copy()
    df = df_month.reset_index(drop=True).copy()

    if analysis_params.moving_average1 is None or analysis_params.moving_average2 is None:
        raise ValueError("Missing 'moving_average1' or 'moving_average2' in analysis_params")

    ma1 = analysis_params.moving_average1
    ma2 = analysis_params.moving_average2

    df["MA_Signal"] = 0

    # Fast from down cross slow
    ma_buy_signal = (df[f"MA {ma1}"] > df[f"MA {ma2}"]) & (df[f"MA {ma1}"].shift(1) <= df[f"MA {ma2}"].shift(1))

    # Fast from up cross slow
    ma_sell_signal = (df[f"MA {ma1}"] < df[f"MA {ma2}"]) & (df[f"MA {ma1}"].shift(1) >= df[f"MA {ma2}"].shift(1))

    df.loc[ma_buy_signal, "MA_Signal"] = 1
    df.loc[ma_sell_signal, "MA_Signal"] = -1
    df["MA_Signal"] = df["MA_Signal"].replace(0, None).ffill().fillna(0)

    # MACD or Stochastic Signals
    trade_lock = False
    macd_state = 1
    stoch_state = 1
    df["MACD_Signal"] = 0
    df["Stoch_Signal"] = 0

    for i in range(1, len(df)):
        current_ma_signal = df["MA_Signal"].iloc[i]
        prev_ma_signal = df["MA_Signal"].iloc[i - 1]

        if current_ma_signal == 1 and not trade_lock:
            if "MACD_Histogram" in df.columns:
                if macd_state == 1 and df["MACD_Histogram"].iloc[i] > 0:
                    macd_state = 2
                elif macd_state == 2 and df["MACD_Histogram"].iloc[i] < 0:
                    df.loc[i, "MACD_Signal"] = 1
                    trade_lock = True
                    macd_state = 1

            if "Stochastic %K" in df.columns:
                if stoch_state == 1 and df["Stochastic %K"].iloc[i] > 50:
                    stoch_state = 2
                elif stoch_state == 2 and df["Stochastic %K"].iloc[i] < 50:
                    df.loc[i, "Stoch_Signal"] = 1
                    trade_lock = True
                    stoch_state = 1

        elif current_ma_signal == -1 and not trade_lock:
            if "MACD_Histogram" in df.columns:
                if macd_state == 1 and df["MACD_Histogram"].iloc[i] < 0:
                    macd_state = 2
                elif macd_state == 2 and df["MACD_Histogram"].iloc[i] > 0:
                    df.loc[i, "MACD_Signal"] = -1
                    trade_lock = True
                    macd_state = 1

            if "Stochastic %K" in df.columns:
                if stoch_state == 1 and df["Stochastic %K"].iloc[i] > 50:
                    stoch_state = 2
                elif stoch_state == 2 and df["Stochastic %K"].iloc[i] < 50:
                    df.loc[i, "Stoch_Signal"] = -1
                    trade_lock = True
                    stoch_state = 1

        if current_ma_signal != prev_ma_signal:
            trade_lock = False

    return df
