
# Binance USDT-M Futures CLI Bot

A CLI-based trading bot for Binance **USDT-M Futures** with market, limit, and advanced order types (Stop-Limit, OCO emulation, TWAP, Grid).  
Structured logging, robust validation, and clear docs included.

> ⚠️ **Use at your own risk.** Prefer **TESTNET** while evaluating.

---

## Features
- **Core Orders (Mandatory)**
  - Market orders
  - Limit orders
- **Advanced Orders (Bonus)**
  - Stop/Take-Profit (aka Stop-Limit style) orders
  - OCO **emulation** for Futures (place TP + SL; auto-cancel the other when one triggers)
  - TWAP (split large orders across time)
  - Grid strategy (buy low / sell high inside a price band)
- **Validation & Logging**
  - Input validation for symbol, side, quantity, price thresholds
  - JSON structured logs to `bot.log`

---

## Setup

### 1) Python
- Python 3.9+ recommended
- Install deps:
```bash
pip install -r requirements.txt
```

### 2) API Keys
- Create `.env` at project root:
```
BINANCE_API_KEY=YOUR_KEY_HERE
BINANCE_API_SECRET=YOUR_SECRET_HERE
# Set to true to use testnet (recommended)
BINANCE_TESTNET=true
# Default leverage if you want (optional)
DEFAULT_LEVERAGE=10
```
- **Testnet Futures**: https://testnet.binancefuture.com/

### 3) Quick Start

From project root:

**Market order**
```bash
python src/market_orders.py BTCUSDT BUY 0.01 --reduce-only
```

**Limit order**
```bash
python src/limit_orders.py BTCUSDT BUY 0.01 --price 60000
```

**Stop/Take-Profit (stop-limit style)**
```bash
python src/advanced/stop_limit.py BTCUSDT SELL 0.01 --stop 61000 --price 60950
```

**OCO (TP + SL emulation)**
```bash
python src/advanced/oco.py BTCUSDT BUY 0.01 --take-profit 61000 --stop-loss 59000
```

**TWAP**
```bash
python src/advanced/twap.py BTCUSDT BUY 0.1 --slices 10 --seconds 15
```

**Grid**
```bash
python src/advanced/grid_strategy.py BTCUSDT --qty 0.01 --low 58000 --high 62000 --levels 6
```

> Add `--testnet false` to hit mainnet (NOT RECOMMENDED).

---

## File Structure
```
[project_root]/
├─ src/
│  ├─ binance_client.py
│  ├─ config.py
│  ├─ logger.py
│  ├─ validators.py
│  ├─ market_orders.py
│  ├─ limit_orders.py
│  ├─ advanced/
│  │  ├─ stop_limit.py
│  │  ├─ oco.py
│  │  ├─ twap.py
│  │  └─ grid_strategy.py
├─ bot.log
├─ report.pdf
├─ README.md
└─ requirements.txt
```

---

## Reproducibility
- No hardcoded filenames
- Env-driven configuration
- Deterministic CLI flags & JSON logging

---

## GitHub
- Create a **private** repo named `[your_name]-binance-bot`
- Push this structure
- Add your instructor as a collaborator

---

## DISCLAIMER
This repository is for **educational purposes**. Futures carry significant risk.
