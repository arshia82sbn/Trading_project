from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Trade:
    """Represents a trading position."""
    time: datetime
    symbol: str
    type: str  # 'buy' or 'sell'
    price: float
    sl: float
    tp: float
    status: str = "open"
    close_time: Optional[datetime] = None
    close_price: Optional[float] = None
    profit_loss: Optional[float] = None
    volume: Optional[float] = None
    balance_after_trade: Optional[float] = None
    comment: str = ""
