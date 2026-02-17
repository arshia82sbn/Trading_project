from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class MovingAverageConfig:
    """Configuration for Moving Average indicator."""
    period: int

@dataclass(frozen=True)
class MACDConfig:
    """Configuration for MACD indicator."""
    short_period: int
    long_period: int
    signal_period: int

@dataclass(frozen=True)
class StochasticConfig:
    """Configuration for Stochastic indicator."""
    k_period: int
    d_period: int
    smoothing_factor: int

@dataclass(frozen=True)
class SymbolInfo:
    """Metadata for a trading symbol."""
    digits: int
    point: float
    tick_value: float
    tick_size: float
    min_volume: float
    max_volume: float
    volume_step: float

DEFAULT_SYMBOL_INFO = {
    "EURUSD": SymbolInfo(
        digits=5, point=0.00001, tick_value=10, tick_size=0.0001,
        min_volume=0.01, max_volume=100.0, volume_step=0.01
    ),
    "USDJPY": SymbolInfo(
        digits=3, point=0.001, tick_value=1000, tick_size=0.01,
        min_volume=0.1, max_volume=50.0, volume_step=0.1
    ),
    "GBPUSD": SymbolInfo(
        digits=5, point=0.00001, tick_value=10, tick_size=0.0001,
        min_volume=0.01, max_volume=200.0, volume_step=0.01
    ),
    "AUDUSD": SymbolInfo(
        digits=5, point=0.00001, tick_value=7, tick_size=0.0001,
        min_volume=0.01, max_volume=150.0, volume_step=0.01
    ),
}

@dataclass(frozen=True)
class TradingConfig:
    """Global configuration for the trading bot."""
    balance: float
    leverage: float
    risk: float
    rr: float
    stoploss: float
    month: int
    year: int = 2023
    moving_average1: Optional[MovingAverageConfig] = None
    moving_average2: Optional[MovingAverageConfig] = None
    macd: Optional[MACDConfig] = None
    stochastic: Optional[StochasticConfig] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "TradingConfig":
        """Create a TradingConfig from a dictionary."""
        ma1 = None
        if "moving_average1" in data:
            ma1 = MovingAverageConfig(period=data["moving_average1"])

        ma2 = None
        if "moving_average2" in data:
            ma2 = MovingAverageConfig(period=data["moving_average2"])

        macd = None
        if "macd" in data:
            macd = MACDConfig(**data["macd"])

        stoch = None
        if "stochastic" in data:
            stoch = StochasticConfig(**data["stochastic"])

        return cls(
            balance=data.get("balance", 1000.0),
            leverage=data.get("leverage", 1.0),
            risk=data.get("risk", 0.01),
            rr=data.get("rr", 2.0),
            stoploss=data.get("stoploss", 50.0),
            month=data.get("month", 1),
            year=data.get("year", 2023),
            moving_average1=ma1,
            moving_average2=ma2,
            macd=macd,
            stochastic=stoch
        )
