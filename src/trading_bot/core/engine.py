from typing import List, Tuple

import pandas as pd

from ..models.config import DEFAULT_SYMBOL_INFO, TradingConfig
from ..models.trading import Trade


class TradingEngine:
    """Core engine for signal generation and trade management."""

    def __init__(self, config: TradingConfig):
        self.config = config

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generates trading signals based on indicators."""
        df = df.copy()

        # Moving Average Crossover Signals
        if not self.config.moving_average1 or not self.config.moving_average2:
            raise ValueError("Moving average configurations are required for signal generation")

        ma1_col = f"MA {self.config.moving_average1.period}"
        ma2_col = f"MA {self.config.moving_average2.period}"

        if ma1_col not in df.columns or ma2_col not in df.columns:
             # Basic signal if MAs are missing? Original code raises ValueError
             raise ValueError(f"Missing {ma1_col} or {ma2_col} in DataFrame")

        df['MA_Signal'] = 0
        # Fast from down cross slow
        ma_buy_signal = (df[ma1_col] > df[ma2_col]) & (df[ma1_col].shift(1) <= df[ma2_col].shift(1))
        # Fast from up cross slow
        ma_sell_signal = (df[ma1_col] < df[ma2_col]) & (df[ma1_col].shift(1) >= df[ma2_col].shift(1))

        df.loc[ma_buy_signal, 'MA_Signal'] = 1
        df.loc[ma_sell_signal, 'MA_Signal'] = -1
        df['MA_Signal'] = df['MA_Signal'].replace(0, None).ffill().fillna(0)

        # MACD or Stochastic Signals
        trade_lock = False
        macd_state = 1
        stoch_state = 1
        df['MACD_Signal'] = 0
        df['Stoch_Signal'] = 0

        # Optimization: iterate over rows as in original code to preserve logic
        for i in range(1, len(df)):
            if df['MA_Signal'].iloc[i] == 1 and not trade_lock:
                if 'MACD_Histogram' in df.columns:
                    if macd_state == 1 and df['MACD_Histogram'].iloc[i] > 0:
                        macd_state = 2
                    elif macd_state == 2 and df['MACD_Histogram'].iloc[i] < 0:
                        df.loc[i, 'MACD_Signal'] = 1
                        trade_lock = True
                        macd_state = 1

                if 'Stochastic %K' in df.columns:
                    if stoch_state == 1 and df['Stochastic %K'].iloc[i] > 50:
                        stoch_state = 2
                    elif stoch_state == 2 and df['Stochastic %K'].iloc[i] < 50:
                        df.loc[i, 'Stoch_Signal'] = 1
                        trade_lock = True
                        stoch_state = 1

            elif df['MA_Signal'].iloc[i] == -1 and not trade_lock:
                if 'MACD_Histogram' in df.columns:
                    if macd_state == 1 and df['MACD_Histogram'].iloc[i] < 0:
                        macd_state = 2
                    elif macd_state == 2 and df['MACD_Histogram'].iloc[i] > 0:
                        df.loc[i, 'MACD_Signal'] = -1
                        trade_lock = True
                        macd_state = 1

                if 'Stochastic %K' in df.columns:
                    if stoch_state == 1 and df['Stochastic %K'].iloc[i] > 50:
                        stoch_state = 2
                    elif stoch_state == 2 and df['Stochastic %K'].iloc[i] < 50:
                        df.loc[i, 'Stoch_Signal'] = -1
                        trade_lock = True
                        stoch_state = 1

            if df['MA_Signal'].iloc[i] != df['MA_Signal'].iloc[i - 1]:
                trade_lock = False

        return df

    def manage_signals(self, df: pd.DataFrame) -> List[Trade]:
        """Converts signals into trade objects."""
        buy_signals = df[(df["MA_Signal"] == 1) & ((df["MACD_Signal"] == 1) | (df["Stoch_Signal"] == 1))]
        sell_signals = df[(df["MA_Signal"] == -1) & ((df["MACD_Signal"] == -1) | (df["Stoch_Signal"] == -1))]

        trades: List[Trade] = []

        # Helper to calculate TP/SL
        def calc_tp_sl(symbol: str, trade_type: str, price: float) -> Tuple[float, float]:
            stoploss_pips = self.config.stoploss
            rr = self.config.rr

            symbol_info = DEFAULT_SYMBOL_INFO.get(symbol)
            if symbol_info:
                point = symbol_info.point
                if symbol_info.digits in [3, 5]:
                    pips_to_calc = stoploss_pips * 10
                else:
                    pips_to_calc = stoploss_pips
                pips_val = pips_to_calc * point
            else:
                point = 0.00001
                pips_val = stoploss_pips * 10 * point

            if trade_type == "buy":
                sl = price - pips_val
                tp = price + rr * (price - sl)
            else:
                sl = price + pips_val
                tp = price - rr * (sl - price)
            return round(tp, 5), round(sl, 5)

        for _, row in buy_signals.iterrows():
            tp, sl = calc_tp_sl('EURUSD', 'buy', row['Close'])
            trades.append(Trade(
                time=row['Time'], symbol='EURUSD', type='buy',
                price=row['Close'], sl=sl, tp=tp, comment=f"buy {len(trades)}"
            ))

        for _, row in sell_signals.iterrows():
            tp, sl = calc_tp_sl('EURUSD', 'sell', row['Close'])
            trades.append(Trade(
                time=row['Time'], symbol='EURUSD', type='sell',
                price=row['Close'], sl=sl, tp=tp, comment=f"sell {len(trades)}"
            ))

        return sorted(trades, key=lambda x: x.time)

    def execute_trades(self, df: pd.DataFrame, trades: List[Trade]) -> List[Trade]:
        """Simulates trade execution and manages open positions."""
        for trade in trades:
            trade_data = df[df['Time'] > trade.time]

            status = "open"
            close_time = None
            close_price = None

            for _, row in trade_data.iterrows():
                price = row['Close']

                # Check MA Cross Exit
                if (trade.type == 'buy' and row['MA_Signal'] == -1) or \
                   (trade.type == 'sell' and row['MA_Signal'] == 1):
                    status = "closed_ma_cross"
                    close_price = price
                    close_time = row['Time']
                    break

                # Check TP/SL
                if trade.type == 'buy':
                    if price >= trade.tp:
                        status = "closed_tp"
                        close_price = trade.tp
                        close_time = row['Time']
                        break
                    elif price <= trade.sl:
                        status = "closed_sl"
                        close_price = trade.sl
                        close_time = row['Time']
                        break
                else: # sell
                    if price <= trade.tp:
                        status = "closed_tp"
                        close_price = trade.tp
                        close_time = row['Time']
                        break
                    elif price >= trade.sl:
                        status = "closed_sl"
                        close_price = trade.sl
                        close_time = row['Time']
                        break

            trade.status = status
            trade.close_time = close_time
            trade.close_price = close_price

        return trades

    def calculate_results(self, trades: List[Trade], initial_balance: float) -> List[Trade]:
        """Calculates profit/loss and balance for each trade."""
        balance = initial_balance
        risk_pct = self.config.risk

        for trade in trades:
            if trade.close_price is None:
                continue

            sl_distance = abs(trade.price - trade.sl)
            if sl_distance == 0:
                volume = 0.01
            else:
                volume = round((risk_pct * balance) / sl_distance, 2)

            if trade.type == 'buy':
                profit_loss = round((trade.close_price - trade.price) * volume, 2)
            else:
                profit_loss = round((trade.price - trade.close_price) * volume, 2)

            balance += profit_loss
            trade.volume = volume
            trade.profit_loss = profit_loss
            trade.balance_after_trade = balance

        return trades
