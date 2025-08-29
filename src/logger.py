
import json
import logging
from logging.handlers import RotatingFileHandler
from datetime import datetime, timezone

def build_logger(log_path: str = "bot.log") -> logging.Logger:
    logger = logging.getLogger("bot")
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)

    handler = RotatingFileHandler(log_path, maxBytes=2_000_000, backupCount=3)
    formatter = logging.Formatter('%(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger

def log_json(logger, **kwargs):
    payload = {"ts": datetime.now(timezone.utc).isoformat()}
    payload.update(kwargs)
    logger.info(json.dumps(payload, ensure_ascii=False))
