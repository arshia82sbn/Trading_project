from typing import Any, Dict, Tuple

import pandas as pd

from ..core.engine import TradingEngine
from ..core.indicators.macd import MACD
from ..core.indicators.moving_average import MovingAverage
from ..core.indicators.stochastic import Stochastic
from ..infra.repository import MarketDataRepository
from ..models.config import TradingConfig
from ..ui.chart import plot_trading_results


class TradingBotFacade:
    """Facade for the trading bot system."""

    def __init__(self, data_base_path: str = "gold csv files"):
        self.repository = MarketDataRepository(data_base_path)

    def process_and_plot(self, csv_path: str, params: Dict[str, Any]) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Processes market data, generates signals, executes trades, and plots results.

        Args:
            csv_path: Path to the market data CSV.
            params: Dictionary of analysis parameters.

        Returns:
            Tuple[pd.DataFrame, pd.DataFrame]: Trades DataFrame and Signals DataFrame.
        """
        config = TradingConfig.from_dict(params)
        engine = TradingEngine(config)

        # 1. Load data
        df = self.repository.get_data_for_period(csv_path, config.year, config.month)

        # 2. Calculate Indicators
        if config.moving_average1:
            df = MovingAverage(config.moving_average1.period).calculate(df)
        if config.moving_average2:
            df = MovingAverage(config.moving_average2.period).calculate(df)
        if config.macd:
            df = MACD(config.macd.short_period, config.macd.long_period, config.macd.signal_period).calculate(df)
        if config.stochastic:
            stoch = Stochastic(
                config.stochastic.k_period, config.stochastic.d_period, config.stochastic.smoothing_factor
            )
            df = stoch.calculate(df)

        # 3. Generate Signals
        df = engine.generate_signals(df)

        # 4. Manage and Execute Trades
        trades = engine.manage_signals(df)
        trades = engine.execute_trades(df, trades)
        trades = engine.calculate_results(trades, config.balance)

        # 5. Plot
        plot_trading_results(df, trades)

        # Convert trades to DataFrame for return (legacy compatibility)
        trades_df = pd.DataFrame([vars(t) for t in trades])

        return trades_df, df
