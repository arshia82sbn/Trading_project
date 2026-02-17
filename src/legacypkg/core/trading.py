from typing import Tuple

import pandas as pd

from legacypkg.core.signals import pips_to_double
from legacypkg.models.data_models import TradeStatus, TradeType


def calc_tp_sl(
    symbol: str, trade_type: TradeType, price: float, stoploss_pips: float = 50.0, rr: float = 2.0
) -> Tuple[float, float]:
    """Calculates Take Profit and Stop Loss levels.

    Args:
        symbol: The trading symbol.
        trade_type: BUY or SELL.
        price: Entry price.
        stoploss_pips: Stop loss in pips.
        rr: Risk/Reward ratio.

    Returns:
        A tuple of (take_profit, stop_loss).
    """
    sl_val = pips_to_double(symbol, stoploss_pips)
    if trade_type == TradeType.BUY:
        sl = price - sl_val
        tp = price + rr * (price - sl)
    else:
        sl = price + sl_val
        tp = price - rr * (sl - price)

    return round(tp, 5), round(sl, 5)


def manage_signals(df: pd.DataFrame, symbol: str = "EURUSD", stoploss: float = 50.0, rr: float = 2.0) -> pd.DataFrame:
    """Identifies entry points and creates initial trade positions.

    Args:
        df: DataFrame with signals.
        symbol: The trading symbol.
        stoploss: Stop loss in pips.
        rr: Risk/Reward ratio.

    Returns:
        DataFrame containing initial trade details.
    """
    buy_signals = df[(df["MA_Signal"] == 1) & ((df["MACD_Signal"] == 1) | (df.get("Stoch_Signal", 0) == 1))]
    sell_signals = df[(df["MA_Signal"] == -1) & ((df["MACD_Signal"] == -1) | (df.get("Stoch_Signal", 0) == -1))]

    trades = []

    for i in range(len(buy_signals)):
        price = buy_signals.iloc[i]["Close"]
        tp, sl = calc_tp_sl(symbol, TradeType.BUY, price, stoploss, rr)
        trades.append(
            {
                "time": buy_signals.iloc[i]["Time"],
                "symbol": symbol,
                "type": TradeType.BUY.value,
                "price": price,
                "sl": sl,
                "tp": tp,
                "comment": f"buy {i}",
            }
        )

    for j in range(len(sell_signals)):
        price = sell_signals.iloc[j]["Close"]
        tp, sl = calc_tp_sl(symbol, TradeType.SELL, price, stoploss, rr)
        trades.append(
            {
                "time": sell_signals.iloc[j]["Time"],
                "symbol": symbol,
                "type": TradeType.SELL.value,
                "price": price,
                "sl": sl,
                "tp": tp,
                "comment": f"sell {j}",
            }
        )

    return pd.DataFrame(trades)


def check_trades(df_with_signals: pd.DataFrame, positions_df: pd.DataFrame) -> pd.DataFrame:
    """Simulates trades to determine their outcomes (TP, SL, or MA Cross).

    Args:
        df_with_signals: DataFrame with all market data and signals.
        positions_df: DataFrame with entry positions.

    Returns:
        Updated positions DataFrame with close details and status.
    """
    if positions_df.empty:
        return positions_df

    positions_df = positions_df.sort_values(by="time").reset_index(drop=True)

    for i, trade in positions_df.iterrows():
        trade_type = trade["type"]
        open_time = trade["time"]
        tp = trade["tp"]
        sl = trade["sl"]
        trade_data = df_with_signals[df_with_signals["Time"] > open_time]

        close_time = None
        close_price = None
        status = TradeStatus.OPEN.value

        for _, row in trade_data.iterrows():
            price = row["Close"]

            # MA Cross Exit
            if "MA_Signal" in row and (
                (trade_type == TradeType.BUY.value and row["MA_Signal"] == -1)
                or (trade_type == TradeType.SELL.value and row["MA_Signal"] == 1)
            ):
                status = TradeStatus.CLOSED_MA_CROSS.value
                close_price = price
                close_time = row["Time"]
                break

            # TP or SL Exit
            if trade_type == TradeType.BUY.value:
                if price >= tp:
                    status = TradeStatus.CLOSED_TP.value
                    close_price = tp
                    close_time = row["Time"]
                    break
                elif price <= sl:
                    status = TradeStatus.CLOSED_SL.value
                    close_price = sl
                    close_time = row["Time"]
                    break
            else:  # SELL
                if price <= tp:
                    status = TradeStatus.CLOSED_TP.value
                    close_price = tp
                    close_time = row["Time"]
                    break
                elif price >= sl:
                    status = TradeStatus.CLOSED_SL.value
                    close_price = sl
                    close_time = row["Time"]
                    break

        positions_df.at[i, "status"] = status
        positions_df.at[i, "close_time"] = close_time
        positions_df.at[i, "close_price"] = close_price

    return positions_df


def calculate_backtest_results(trades_df: pd.DataFrame, initial_balance: float, risk: float = 0.01) -> pd.DataFrame:
    """Calculates balance evolution and trade volumes.

    Args:
        trades_df: DataFrame with closed trades.
        initial_balance: Initial account balance.
        risk: Risk percentage per trade.

    Returns:
        DataFrame with profit/loss and balance details.
    """
    if trades_df.empty:
        return trades_df

    trades_df = trades_df.sort_values(by="time").reset_index(drop=True)
    balance = initial_balance
    results = []

    for _, trade in trades_df.iterrows():
        if trade["close_price"] is None or pd.isna(trade["close_price"]):
            continue

        sl_distance = abs(trade["price"] - trade["sl"])
        if sl_distance == 0:
            volume = 0.0
        else:
            volume = round((risk * balance) / sl_distance, 2)

        if trade["type"] == TradeType.BUY.value:
            profit_loss = round((trade["close_price"] - trade["price"]) * volume, 2)
        else:
            profit_loss = round((trade["price"] - trade["close_price"]) * volume, 2)

        balance += profit_loss
        results.append(
            {
                "time": trade["time"],
                "close_time": trade["close_time"],
                "price": trade["price"],
                "close_price": trade["close_price"],
                "type": trade["type"],
                "status": trade["status"],
                "tp": trade["tp"],
                "sl": trade["sl"],
                "profit_loss": profit_loss,
                "volume": volume,
                "balance_after_trade": balance,
            }
        )

    return pd.DataFrame(results)
