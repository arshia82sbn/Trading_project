from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Dict, Optional


class TradeType(Enum):
    BUY = "buy"
    SELL = "sell"


class TradeStatus(Enum):
    OPEN = "open"
    CLOSED_TP = "closed_tp"
    CLOSED_SL = "closed_sl"
    CLOSED_MA_CROSS = "closed_ma_cross"


@dataclass
class SymbolInfo:
    digits: int
    point: float
    tick_value: float
    tick_size: float
    min_volume: float
    max_volume: float
    volume_step: float


SYMBOL_INFO: Dict[str, SymbolInfo] = {
    "EURUSD": SymbolInfo(
        digits=5,
        point=0.00001,
        tick_value=10,
        tick_size=0.0001,
        min_volume=0.01,
        max_volume=100.0,
        volume_step=0.01,
    ),
    "USDJPY": SymbolInfo(
        digits=3,
        point=0.001,
        tick_value=1000,
        tick_size=0.01,
        min_volume=0.1,
        max_volume=50.0,
        volume_step=0.1,
    ),
    "GBPUSD": SymbolInfo(
        digits=5,
        point=0.00001,
        tick_value=10,
        tick_size=0.0001,
        min_volume=0.01,
        max_volume=200.0,
        volume_step=0.01,
    ),
    "AUDUSD": SymbolInfo(
        digits=5,
        point=0.00001,
        tick_value=7,
        tick_size=0.0001,
        min_volume=0.01,
        max_volume=150.0,
        volume_step=0.01,
    ),
}


@dataclass
class Trade:
    time: datetime
    symbol: str
    type: TradeType
    price: float
    sl: float
    tp: float
    volume: Optional[float] = None
    close_time: Optional[datetime] = None
    close_price: Optional[float] = None
    status: TradeStatus = TradeStatus.OPEN
    profit_loss: Optional[float] = None
    balance_after_trade: Optional[float] = None
    magic: int = 0
    comment: str = ""


@dataclass
class AnalysisParams:
    balance: float
    leverage: float
    risk: float
    rr: float
    stoploss: float
    month: int
    year: int = 2023
    symbol: str = "EURUSD"
    moving_average1: Optional[int] = None
    moving_average2: Optional[int] = None
    macd: Optional[Dict[str, int]] = None
    stochastic: Optional[Dict[str, int]] = None
