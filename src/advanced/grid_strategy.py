
import argparse, time
from ..validators import validate_symbol, validate_positive_float
from ..binance_client import BinanceFuturesClient

def ladder_prices(low: float, high: float, levels: int):
    step = (high - low) / (levels - 1)
    return [round(low + i*step, 2) for i in range(levels)]

def main():
    parser = argparse.ArgumentParser(description="Simple GRID strategy for Binance Futures")
    parser.add_argument("symbol")
    parser.add_argument("--qty", type=float, required=True)
    parser.add_argument("--low", type=float, required=True)
    parser.add_argument("--high", type=float, required=True)
    parser.add_argument("--levels", type=int, default=6)
    parser.add_argument("--poll", type=float, default=5.0)
    parser.add_argument("--testnet", default=None, type=lambda x: x.lower() in ('1','true','yes','y'))
    args = parser.parse_args()

    symbol = validate_symbol(args.symbol)
    qty = validate_positive_float("qty", args.qty)
    low = validate_positive_float("low", args.low)
    high = validate_positive_float("high", args.high)
    levels = max(3, int(args.levels))

    client = BinanceFuturesClient(testnet=args.testnet)
    prices = ladder_prices(low, high, levels)

    # Place initial grid: buy limits in lower half, sell limits in upper half
    mid = (low + high) / 2
    buy_orders, sell_orders = [], []
    for p in prices:
        if p < mid:
            buy_orders.append(client.new_order(symbol=symbol, side="BUY", type="LIMIT", timeInForce="GTC", price=p, quantity=qty))
        elif p > mid:
            sell_orders.append(client.new_order(symbol=symbol, side="SELL", type="LIMIT", timeInForce="GTC", price=p, quantity=qty))

    print({"placed_buys": len(buy_orders), "placed_sells": len(sell_orders)})

    # Monitor & re-place opposite upon fills (very simple loop)
    id_by_price = {}
    for o in buy_orders + sell_orders:
        id_by_price[float(o["price"])] = o["orderId"]

    try:
        while True:
            time.sleep(args.poll)
            # Check each order status
            to_place = []
            for p, oid in list(id_by_price.items()):
                try:
                    st = client.order_status(symbol, oid)
                except Exception:
                    continue
                if st.get("status") == "FILLED":
                    # If buy filled at p, place a sell above at next grid; vice versa
                    if p < mid:
                        # find next higher grid
                        higher = sorted([x for x in prices if x > p])
                        if higher:
                            to_place.append(("SELL","LIMIT", higher[0]))
                    else:
                        lower = sorted([x for x in prices if x < p], reverse=True)
                        if lower:
                            to_place.append(("BUY","LIMIT", lower[0]))
                    # remove filled track
                    del id_by_price[p]

            for side, typ, price in to_place:
                o = client.new_order(symbol=symbol, side=side, type=typ, timeInForce="GTC", price=price, quantity=qty)
                id_by_price[float(o["price"])] = o["orderId"]
    except KeyboardInterrupt:
        print("Stopping grid monitor...")
