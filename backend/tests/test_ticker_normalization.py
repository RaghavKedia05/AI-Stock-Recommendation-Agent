import pytest

from app.core.api_error_handlers import ApplicationError
from app.market_data.normalize_ticker_symbol import normalize_ticker_symbol


@pytest.mark.parametrize(("raw", "expected"), [(" aapl ", "AAPL"), ("reliance.ns", "RELIANCE.NS"), ("^gspc", "^GSPC")])
def test_normalizes_supported_symbols(raw: str, expected: str) -> None:
    assert normalize_ticker_symbol(raw) == expected


@pytest.mark.parametrize("raw", ["", "../secret", "AAPL!", "a" * 16])
def test_rejects_unsafe_symbols(raw: str) -> None:
    with pytest.raises(ApplicationError):
        normalize_ticker_symbol(raw)
