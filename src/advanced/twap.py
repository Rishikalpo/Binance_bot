
import argparse, time, math
from ..validators import validate_symbol, validate_side, validate_positive_float
from ..binance_client import BinanceFuturesClient

def main():
    parser = argparse.ArgumentParser(description="TWAP: split qty into equal slices over time")
    parser.add_argument("symbol")
    parser.add_argument("side", choices=["BUY","SELL"])
    parser.add_argument("quantity", type=float, help="Total quantity")
    parser.add_argument("--slices", type=int, default=10)
    parser.add_argument("--seconds", type=float, default=10.0, help="Interval between slices")
    parser.add_argument("--limit-offset-bps", type=float, default=0.0, help="Place LIMIT around mid by this many bps (+ buy, - sell)")
    parser.add_argument("--testnet", default=None, type=lambda x: x.lower() in ('1','true','yes','y'))
    args = parser.parse_args()

    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    total_qty = validate_positive_float("quantity", args.quantity)
    slices = max(1, int(args.slices))
    interval = float(args.seconds)

    client = BinanceFuturesClient(testnet=args.testnet)
    slice_qty = round(total_qty / slices, 8)

    for i in range(slices):
        px = float(client.price(symbol)["price"])
        price = None
        order_type = "MARKET"
        if args.limit_offset_bps != 0.0:
            bps = args.limit_offset_bps / 10000.0
            # buy above mid (cross) or sell below mid for faster fills
            adj = px * (1 + bps if side == "BUY" else 1 - bps)
            price = round(adj, 2)
            order_type = "LIMIT"

        payload = dict(symbol=symbol, side=side, type=order_type, quantity=slice_qty)
        if price:
            payload.update(timeInForce="GTC", price=price)

        out = client.new_order(**payload)
        print({"slice": i+1, "order": out})
        if i < slices - 1:
            time.sleep(interval)
