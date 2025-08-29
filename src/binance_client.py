
import time, hmac, hashlib
import requests
from urllib.parse import urlencode
from typing import Dict, Any, Optional
from .config import load_settings
from .logger import build_logger, log_json

class BinanceFuturesClient:
    def __init__(self, testnet: Optional[bool]=None):
        self.settings = load_settings()
        if testnet is not None:
            self.settings.testnet = testnet
        self.base = "https://testnet.binancefuture.com/fapi/v1" if self.settings.testnet else "https://fapi.binance.com/fapi/v1"
        self.s = requests.Session()
        self.s.headers.update({"X-MBX-APIKEY": self.settings.api_key})
        self.log = build_logger()

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        qs = urlencode(params, doseq=True)
        sig = hmac.new(self.settings.api_secret.encode(), qs.encode(), hashlib.sha256).hexdigest()
        params["signature"] = sig
        return params

    def _get(self, path: str, params: Dict[str, Any]|None=None, signed=False):
        params = params or {}
        if signed:
            params.update({"timestamp": int(time.time()*1000), "recvWindow": 5000})
            params = self._sign(params)
        url = f"{self.base}{path}"
        r = self.s.get(url, params=params, timeout=30)
        return self._handle(r)

    def _post(self, path: str, params: Dict[str, Any], signed=True):
        if signed:
            params.update({"timestamp": int(time.time()*1000), "recvWindow": 5000})
            params = self._sign(params)
        url = f"{self.base}{path}"
        r = self.s.post(url, params=params, timeout=30)
        return self._handle(r)

    def _delete(self, path: str, params: Dict[str, Any], signed=True):
        if signed:
            params.update({"timestamp": int(time.time()*1000), "recvWindow": 5000})
            params = self._sign(params)
        url = f"{self.base}{path}"
        r = self.s.delete(url, params=params, timeout=30)
        return self._handle(r)

    def _handle(self, resp):
        try:
            data = resp.json()
        except Exception:
            resp.raise_for_status()
            raise
        if resp.status_code >= 400:
            log_json(self.log, level="error", event="http_error", status=resp.status_code, body=data)
            raise RuntimeError(data)
        return data

    # Public endpoints
    def price(self, symbol: str):
        return self._get("/ticker/price", {"symbol": symbol})

    # Account endpoints
    def set_leverage(self, symbol: str, leverage: int):
        return self._post("/leverage", {"symbol": symbol, "leverage": leverage})

    def new_order(self, **kwargs):
        # kwargs e.g. symbol, side, type, quantity, price, timeInForce, reduceOnly, stopPrice, workingType
        out = self._post("/order", kwargs)
        log_json(self.log, level="info", event="new_order", request=kwargs, response=out)
        return out

    def cancel_order(self, symbol: str, orderId: int):
        out = self._delete("/order", {"symbol": symbol, "orderId": orderId})
        log_json(self.log, level="info", event="cancel_order", orderId=orderId, response=out)
        return out

    def open_orders(self, symbol: str):
        return self._get("/openOrders", {"symbol": symbol}, signed=True)

    def order_status(self, symbol: str, orderId: int):
        return self._get("/order", {"symbol": symbol, "orderId": orderId}, signed=True)
