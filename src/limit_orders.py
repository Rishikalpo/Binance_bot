
import argparse
from .validators import validate_symbol, validate_side, validate_positive_float
from .binance_client import BinanceFuturesClient
from .config import load_settings
from .logger import build_logger, log_json

def main():
    parser = argparse.ArgumentParser(description="Place a LIMIT order on Binance USDT-M Futures")
    parser.add_argument("symbol")
    parser.add_argument("side", choices=["BUY","SELL"])
    parser.add_argument("quantity", type=float)
    parser.add_argument("--price", required=True, type=float)
    parser.add_argument("--time-in-force", default="GTC", choices=["GTC","IOC","FOK","GTX"])
    parser.add_argument("--reduce-only", action="store_true")
    parser.add_argument("--testnet", default=None, type=lambda x: x.lower() in ("1","true","yes","y"))
    args = parser.parse_args()

    log = build_logger()
    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    qty = validate_positive_float("quantity", args.quantity)
    price = validate_positive_float("price", args.price)

    client = BinanceFuturesClient(testnet=args.testnet)
    settings = load_settings()
    try:
        client.set_leverage(symbol, settings.default_leverage)
    except Exception as e:
        log_json(log, level="warning", event="set_leverage_failed", error=str(e))

    order = client.new_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        timeInForce=args.time_in_force,
        price=price,
        quantity=qty,
        reduceOnly=args.reduce_only
    )
    print(order)

if __name__ == "__main__":
    main()
