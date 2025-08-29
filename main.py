import subprocess
import sys

def run_command(cmd):
    """Run a Python script with the given command list."""
    try:
        subprocess.run([sys.executable, "-m"] + cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")

def main():
    print("\n=== Binance Futures CLI Bot ===")
    print("Select an option:")
    print("1. Market Order")
    print("2. Limit Order")
    print("3. Stop-Limit Order")
    print("4. OCO (Take Profit + Stop Loss)")
    print("5. TWAP (Time-Weighted Avg Price)")
    print("6. Grid Strategy")
    print("0. Exit")

    choice = input("\nEnter choice: ").strip()

    if choice == "1":
        symbol = input("Symbol (e.g., BTCUSDT): ")
        side = input("Side (BUY/SELL): ")
        qty = input("Quantity: ")
        cmd = ["src.market_orders", symbol, side, qty]
        run_command(cmd)

    elif choice == "2":
        symbol = input("Symbol (e.g., BTCUSDT): ")
        side = input("Side (BUY/SELL): ")
        qty = input("Quantity: ")
        price = input("Limit price: ")
        cmd = ["src.limit_orders", symbol, side, qty, "--price", price]
        run_command(cmd)

    elif choice == "3":
        symbol = input("Symbol: ")
        side = input("Side (BUY/SELL): ")
        qty = input("Quantity: ")
        stop = input("Stop price: ")
        price = input("Limit price: ")
        cmd = ["src.advanced.stop_limit", symbol, side, qty, "--stop", stop, "--price", price]
        run_command(cmd)

    elif choice == "4":
        symbol = input("Symbol: ")
        side = input("Side (BUY/SELL): ")
        qty = input("Quantity: ")
        tp = input("Take-profit price: ")
        sl = input("Stop-loss price: ")
        cmd = ["src.advanced.oco", symbol, side, qty, "--take-profit", tp, "--stop-loss", sl]
        run_command(cmd)

    elif choice == "5":
        symbol = input("Symbol: ")
        side = input("Side (BUY/SELL): ")
        qty = input("Total Quantity: ")
        slices = input("Number of slices: ")
        seconds = input("Seconds between slices: ")
        cmd = ["src.advanced.twap", symbol, side, qty, "--slices", slices, "--seconds", seconds]
        run_command(cmd)

    elif choice == "6":
        symbol = input("Symbol: ")
        qty = input("Quantity per level: ")
        low = input("Low price: ")
        high = input("High price: ")
        levels = input("Number of levels: ")
        cmd = ["src.advanced.grid_strategy", symbol, "--qty", qty, "--low", low, "--high", high, "--levels", levels]
        run_command(cmd)

    elif choice == "0":
        print("Exiting...")
        return

    else:
        print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()
