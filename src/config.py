
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Settings:
    api_key: str
    api_secret: str
    testnet: bool = True
    default_leverage: int = 10

def load_settings() -> Settings:
    key = os.getenv("BINANCE_API_KEY","")
    sec = os.getenv("BINANCE_API_SECRET","")
    testnet = os.getenv("BINANCE_TESTNET","true").lower() in ("1","true","yes","y")
    lev = int(os.getenv("DEFAULT_LEVERAGE","10"))
    if not key or not sec:
        raise ValueError("BINANCE_API_KEY / BINANCE_API_SECRET missing. Create a .env file.")
    return Settings(key, sec, testnet, lev)
