import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def plot_backtest_results(trades_df: pd.DataFrame, df_with_signals: pd.DataFrame) -> None:
    """Plots candlestick charts, indicators, and trade results.

    Args:
        trades_df: DataFrame with backtest results.
        df_with_signals: DataFrame with market data and indicators.
    """
    fig = make_subplots(
        rows=3,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        subplot_titles=("Candlestick", "MACD", "Stochastic"),
        row_heights=[0.6, 0.2, 0.2],
    )

    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df_with_signals["Time"],
            open=df_with_signals["Open"],
            high=df_with_signals["High"],
            low=df_with_signals["Low"],
            close=df_with_signals["Close"],
            name="Candlestick",
        ),
        row=1,
        col=1,
    )

    # Moving Averages
    ma_colors = ["blue", "black"]
    ma_count = 0
    for col in df_with_signals.columns:
        if col.startswith("MA "):
            color = ma_colors[ma_count % len(ma_colors)]
            fig.add_trace(
                go.Scattergl(
                    x=df_with_signals["Time"],
                    y=df_with_signals[col],
                    mode="lines",
                    name=col,
                    line=dict(color=color, width=1.5),
                ),
                row=1,
                col=1,
            )
            ma_count += 1

    # MACD
    if "MACD" in df_with_signals.columns:
        fig.add_trace(
            go.Scattergl(
                x=df_with_signals["Time"],
                y=df_with_signals["MACD"],
                mode="lines",
                name="MACD",
                line=dict(color="blue", width=1.5),
            ),
            row=2,
            col=1,
        )
        fig.add_trace(
            go.Scattergl(
                x=df_with_signals["Time"],
                y=df_with_signals["MACD_signal"],
                mode="lines",
                name="MACD Signal",
                line=dict(color="orange", width=1.5),
            ),
            row=2,
            col=1,
        )
        fig.add_trace(
            go.Bar(
                x=df_with_signals["Time"],
                y=df_with_signals["MACD_Histogram"],
                name="MACD Histogram",
                marker=dict(color=np.where(df_with_signals["MACD_Histogram"] > 0, "green", "red")),
            ),
            row=2,
            col=1,
        )

    # Stochastic
    if "Stochastic %D" in df_with_signals.columns:
        fig.add_trace(
            go.Scattergl(
                x=df_with_signals["Time"],
                y=df_with_signals["Stochastic %D"],
                mode="lines",
                name="Stochastic %D",
                line=dict(color="blue", width=1.5),
            ),
            row=3,
            col=1,
        )
        fig.add_trace(
            go.Scattergl(
                x=df_with_signals["Time"],
                y=df_with_signals["Stochastic %K_smooth"],
                mode="lines",
                name="Stochastic %K",
                line=dict(color="orange", width=1.5),
            ),
            row=3,
            col=1,
        )

    # Signals
    buy_signals = df_with_signals[
        (df_with_signals["MA_Signal"] == 1)
        & ((df_with_signals["MACD_Signal"] == 1) | (df_with_signals.get("Stoch_Signal", 0) == 1))
    ]
    fig.add_trace(
        go.Scattergl(
            x=buy_signals["Time"],
            y=buy_signals["Close"],
            mode="markers",
            marker=dict(size=10, color="green", symbol="triangle-up"),
            name="Buy Signal",
        ),
        row=1,
        col=1,
    )

    sell_signals = df_with_signals[
        (df_with_signals["MA_Signal"] == -1)
        & ((df_with_signals["MACD_Signal"] == -1) | (df_with_signals.get("Stoch_Signal", 0) == -1))
    ]
    fig.add_trace(
        go.Scattergl(
            x=sell_signals["Time"],
            y=sell_signals["Close"],
            mode="markers",
            marker=dict(size=10, color="red", symbol="triangle-down"),
            name="Sell Signal",
        ),
        row=1,
        col=1,
    )

    # Rectangles for trades
    for i in range(len(trades_df)):
        trade = trades_df.iloc[i]
        fig.add_shape(
            type="rect",
            x0=trade["time"],
            x1=trade["close_time"],
            y0=trade["price"],
            y1=trade["close_price"],
            line=dict(color="green") if trade["type"] == "buy" else dict(color="red"),
            fillcolor="green" if trade["profit_loss"] > 0 else "red",
            opacity=0.3,
            row=1,
            col=1,
        )

        hover_text = (
            f"Open Time: {trade['time']}<br>"
            f"Close Time: {trade['close_time']}<br>"
            f"Open Price: {trade['price']}<br>"
            f"Close Price: {trade['close_price']}<br>"
            f"Type: {trade['type']}<br>"
            f"Volume: {trade['volume']}<br>"
            f"Status: {trade['status']}<br>"
            f"Profit_Loss: {trade['profit_loss']}<br>"
            f"Balance: {trade['balance_after_trade']}<br>"
        )
        fig.add_trace(
            go.Scattergl(
                x=[trade["close_time"]],
                y=[trade["price"]],
                mode="markers",
                marker=dict(size=10, color="rgba(0,0,0,0)"),
                hovertext=hover_text,
                hoverinfo="text",
                showlegend=False,
            ),
            row=1,
            col=1,
        )

    fig.update_layout(
        title="Trading Backtest Results", xaxis_title="Date", yaxis_title="Price", xaxis_rangeslider_visible=False
    )
    fig.show()
