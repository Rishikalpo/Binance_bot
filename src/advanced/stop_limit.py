
import argparse
from ..validators import validate_symbol, validate_side, validate_positive_float
from ..binance_client import BinanceFuturesClient

def main():
    parser = argparse.ArgumentParser(description="Place stop-limit style order: stop triggers a limit order")
    parser.add_argument("symbol")
    parser.add_argument("side", choices=["BUY","SELL"])
    parser.add_argument("quantity", type=float)
    parser.add_argument("--stop", required=True, type=float, help="Stop price (trigger)")
    parser.add_argument("--price", required=True, type=float, help="Limit price once triggered")
    parser.add_argument("--time-in-force", default="GTC", choices=["GTC","IOC","FOK","GTX"])
    parser.add_argument("--testnet", default=None, type=lambda x: x.lower() in ("1","true","yes","y"))
    args = parser.parse_args()

    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    qty = validate_positive_float("quantity", args.quantity)
    stop = validate_positive_float("stop", args.stop)
    price = validate_positive_float("price", args.price)

    # FUTURES: STOP/TAKE_PROFIT with type=STOP or TAKE_PROFIT and 'price' + 'stopPrice'
    order_type = "STOP" if side == "BUY" else "STOP"  # semantic; direction handled by side
    client = BinanceFuturesClient(testnet=args.testnet)

    order = client.new_order(
        symbol=symbol,
        side=side,
        type="STOP",
        timeInForce=args.time_in_force,
        quantity=qty,
        price=price,
        stopPrice=stop,
        workingType="MARK_PRICE"  # safer on futures
    )
    print(order)

if __name__ == "__main__":
    main()
