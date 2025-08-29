
from typing import Literal

Side = Literal["BUY","SELL"]

def validate_symbol(symbol: str) -> str:
    if not symbol or not symbol.endswith("USDT"):
        raise ValueError("Symbol must be like BTCUSDT, ETHUSDT, etc.")
    return symbol.upper()

def validate_side(side: str) -> Side:
    side_u = side.upper()
    if side_u not in ("BUY","SELL"):
        raise ValueError("side must be BUY or SELL")
    return side_u  # type: ignore

def validate_positive_float(name: str, value: float) -> float:
    try:
        v = float(value)
    except Exception:
        raise ValueError(f"{name} must be a number")
    if v <= 0:
        raise ValueError(f"{name} must be > 0")
    return v

def validate_price_bounds(price: float, stop: float|None=None):
    if stop is None:
        return
    if price <= 0 or stop <= 0:
        raise ValueError("price/stop must be > 0")
