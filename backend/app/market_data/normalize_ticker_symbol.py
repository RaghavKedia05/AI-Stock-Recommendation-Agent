import re

from app.core.api_error_handlers import ApplicationError

TICKER_PATTERN = re.compile(r"^[A-Z0-9^][A-Z0-9.\-^=]{0,14}$")


def normalize_ticker_symbol(raw_symbol: str) -> str:
    symbol = raw_symbol.strip().upper()
    if not TICKER_PATTERN.fullmatch(symbol):
        raise ApplicationError(
            "Ticker must contain 1-15 letters, numbers, dots, hyphens, ^, or =.",
            "invalid_ticker",
            422,
        )
    return symbol
