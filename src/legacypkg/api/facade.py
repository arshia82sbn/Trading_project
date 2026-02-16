from typing import Tuple

import pandas as pd

from legacypkg.core.indicators import calculate_macd, calculate_moving_averages, calculate_stochastic
from legacypkg.core.signals import generate_signals
from legacypkg.core.trading import calculate_backtest_results, check_trades, manage_signals
from legacypkg.infra.storage import load_csv_data
from legacypkg.infra.visualization import plot_backtest_results
from legacypkg.models.data_models import AnalysisParams


class TradingBotFacade:
    """Facade class to provide a simple interface for the trading bot."""

    def run_analysis_and_plot(self, csv_path: str, params: AnalysisParams) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """Runs the full analysis pipeline: load data, calculate indicators, generate signals, backtest, and plot.

        Args:
            csv_path: Path to the input CSV data.
            params: Analysis and trading parameters.

        Returns:
            A tuple of (trades_df, df_with_signals).
        """
        # 1. Load data
        df = load_csv_data(csv_path)

        # 2. Calculate Indicators
        if params.moving_average1:
            df = calculate_moving_averages(df, params.moving_average1)
        if params.moving_average2:
            df = calculate_moving_averages(df, params.moving_average2)

        if params.macd:
            df = calculate_macd(
                df,
                params.macd["short_period"],
                params.macd["long_period"],
                params.macd["signal_period"]
            )

        if params.stochastic:
            df = calculate_stochastic(
                df,
                params.stochastic["k_period"],
                params.stochastic["d_period"],
                params.stochastic["smoothing_factor"]
            )

        # 3. Generate Signals
        df_with_signals = generate_signals(df, year=params.year, month=params.month, analysis_params=params)

        # 4. Backtest
        initial_trades = manage_signals(df_with_signals, symbol=params.symbol, stoploss=params.stoploss, rr=params.rr)
        checked_trades = check_trades(df_with_signals, initial_trades)
        trades_df = calculate_backtest_results(checked_trades, params.balance, risk=params.risk / 100.0)

        # 5. Plot
        plot_backtest_results(trades_df, df_with_signals)

        return trades_df, df_with_signals
