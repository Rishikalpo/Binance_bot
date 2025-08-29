
import argparse, time
from ..validators import validate_symbol, validate_side, validate_positive_float
from ..binance_client import BinanceFuturesClient

def main():
    parser = argparse.ArgumentParser(description="OCO emulation (place TP and SL; cancel the other when one executes)")
    parser.add_argument("symbol")
    parser.add_argument("side", choices=["BUY","SELL"], help="Side of the INITIAL position/order")
    parser.add_argument("quantity", type=float)
    parser.add_argument("--take-profit", required=True, type=float, dest="tp")
    parser.add_argument("--stop-loss", required=True, type=float, dest="sl")
    parser.add_argument("--poll", type=float, default=2.5, help="Seconds between checks")
    parser.add_argument("--testnet", default=None, type=lambda x: x.lower() in ('1','true','yes','y'))
    args = parser.parse_args()

    symbol = validate_symbol(args.symbol)
    side = validate_side(args.side)
    qty = validate_positive_float("quantity", args.quantity)
    tp = validate_positive_float("take-profit", args.tp)
    sl = validate_positive_float("stop-loss", args.sl)

    # For a long position, TP is a SELL at tp; SL is a SELL stop-market at sl.
    # For a short, TP is a BUY at tp; SL is a BUY stop-market at sl.
    exit_side = "SELL" if side == "BUY" else "BUY"

    client = BinanceFuturesClient(testnet=args.testnet)

    # place TP (TAKE_PROFIT_MARKET) and SL (STOP_MARKET)
    tp_order = client.new_order(
        symbol=symbol, side=exit_side, type="TAKE_PROFIT_MARKET",
        stopPrice=tp, closePosition=True, workingType="MARK_PRICE"
    )
    sl_order = client.new_order(
        symbol=symbol, side=exit_side, type="STOP_MARKET",
        stopPrice=sl, closePosition=True, workingType="MARK_PRICE"
    )

    tp_id = tp_order.get("orderId")
    sl_id = sl_order.get("orderId")

    print({"tp_order": tp_order, "sl_order": sl_order})

    # Poll for execution; cancel the other
    while True:
        time.sleep(args.poll)
        tp_status = client.order_status(symbol, tp_id).get("status")
        sl_status = client.order_status(symbol, sl_id).get("status")

        if tp_status == "FILLED" and sl_status != "FILLED":
            client.cancel_order(symbol, sl_id)
            print("TP filled; SL canceled.")
            break
        if sl_status == "FILLED" and tp_status != "FILLED":
            client.cancel_order(symbol, tp_id)
            print("SL filled; TP canceled.")
            break
        if tp_status in ("CANCELED","EXPIRED") and sl_status in ("CANCELED","EXPIRED"):
            print("Both orders inactive; exiting.")
            break
