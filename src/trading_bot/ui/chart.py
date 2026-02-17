from typing import List

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from ..models.trading import Trade


def plot_trading_results(df: pd.DataFrame, trades: List[Trade]) -> None:
    """Plots the trading results using Plotly."""
    from plotly.subplots import make_subplots

    fig = make_subplots(
        rows=3, cols=1, shared_xaxes=True,
        vertical_spacing=0.1, subplot_titles=('Candlestick', 'MACD', 'Stochastic'),
        row_heights=[0.6, 0.2, 0.2])

    # Candlestick chart
    fig.add_trace(go.Candlestick(
        x=df['Time'],
        open=df['Open'], high=df['High'],
        low=df['Low'], close=df['Close'],
        name='Candlestick'), row=1, col=1)

    # Indicators
    # Moving Averages
    for col in df.columns:
        if 'MA ' in col:
            fig.add_trace(go.Scattergl(x=df['Time'], y=df[col],
                mode='lines', name=col,
                line=dict(width=1.5)), row=1, col=1)

    # MACD
    if 'MACD' in df.columns:
        fig.add_trace(go.Scattergl(
            x=df['Time'], y=df['MACD'],
            mode='lines', name='MACD',
            line=dict(color='blue', width=1.5)), row=2, col=1)

        fig.add_trace(go.Scattergl(
            x=df['Time'], y=df['MACD_signal'],
            mode='lines', name='MACD Signal',
            line=dict(color='orange', width=1.5)), row=2, col=1)

        fig.add_trace(go.Bar(
            x=df['Time'], y=df['MACD_Histogram'],
            name="MACD Histogram",
            marker=dict(color=np.where(df['MACD_Histogram'] > 0, 'green', 'red'))
        ), row=2, col=1)

    # Stochastic
    if 'Stochastic %D' in df.columns:
        fig.add_trace(go.Scattergl(
            x=df['Time'], y=df['Stochastic %D'],
            mode='lines', name='Stochastic %D', line=dict(color='blue', width=1.5)
        ), row=3, col=1)

        fig.add_trace(go.Scattergl(
            x=df['Time'], y=df['Stochastic %K_smooth'],
            mode='lines', name='Stochastic %K', line=dict(color='orange', width=1.5)
        ), row=3, col=1)

    # Signals
    buy_signals = df[(df['MA_Signal'] == 1) & ((df['MACD_Signal'] == 1) | (df['Stoch_Signal'] == 1))]
    fig.add_trace(go.Scattergl(
        x=buy_signals['Time'], y=buy_signals['Close'],
        mode='markers', marker=dict(size=10, color='green', symbol='triangle-up'),
        name='Buy Signal'
    ), row=1, col=1)

    sell_signals = df[(df['MA_Signal'] == -1) & ((df['MACD_Signal'] == -1) | (df['Stoch_Signal'] == -1))]
    fig.add_trace(go.Scattergl(
        x=sell_signals['Time'], y=sell_signals['Close'],
        mode='markers', marker=dict(size=10, color='red', symbol='triangle-down'),
        name='Sell Signal'
    ), row=1, col=1)

    # Trade Rectangles
    for trade in trades:
        if trade.close_time is None:
            continue

        color = "green" if trade.type == "buy" else "red"
        fill_color = "green" if (trade.profit_loss or 0) > 0 else "red"

        fig.add_shape(
            type="rect",
            x0=trade.time, x1=trade.close_time,
            y0=trade.price, y1=trade.close_price,
            line=dict(color=color),
            fillcolor=fill_color,
            opacity=0.3,
            row=1, col=1
        )

        hover_text = (
            f"Type: {trade.type}<br>"
            f"Open: {trade.price} at {trade.time}<br>"
            f"Close: {trade.close_price} at {trade.close_time}<br>"
            f"P/L: {trade.profit_loss}<br>"
            f"Balance: {trade.balance_after_trade}"
        )

        fig.add_trace(go.Scattergl(
            x=[trade.close_time], y=[trade.price],
            mode="markers", marker=dict(size=10, color="rgba(0,0,0,0)"),
            hovertext=hover_text, hoverinfo="text", showlegend=False
        ), row=1, col=1)

    fig.update_layout(
        title="Trading Analysis Results",
        xaxis_title="Time",
        yaxis_title="Price",
        xaxis_rangeslider_visible=False,
        height=800
    )
    fig.show()
