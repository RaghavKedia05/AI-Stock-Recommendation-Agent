from fastapi import APIRouter, Query

from app.machine_learning.calculate_technical_indicators import calculate_technical_indicators
from app.market_data.download_stock_history import download_stock_history
from app.schemas.stock_market_data_schemas import StockHistoryPoint, StockOverviewResponse

router = APIRouter(prefix="/stocks", tags=["market data"])
SUGGESTED_STOCKS = [
    {"ticker": "AAPL", "name": "Apple"},
    {"ticker": "MSFT", "name": "Microsoft"},
    {"ticker": "NVDA", "name": "NVIDIA"},
    {"ticker": "TSLA", "name": "Tesla"},
    {"ticker": "RELIANCE.NS", "name": "Reliance Industries"},
    {"ticker": "TCS.NS", "name": "Tata Consultancy Services"},
]


@router.get("/search")
def search_stocks(query: str = Query(default="", max_length=15)) -> dict:
    term = query.strip().upper()
    matches = [item for item in SUGGESTED_STOCKS if term in item["ticker"] or term in item["name"].upper()]
    return {"results": matches[:8], "notice": "Curated suggestions; analysis validates symbols with Yahoo Finance."}


def _overview(history) -> StockOverviewResponse:
    latest, previous = history.frame.iloc[-1], history.frame.iloc[-2]
    change = float(latest["Close"] - previous["Close"])
    return StockOverviewResponse(
        ticker=history.ticker,
        company_name=history.company_name,
        exchange=history.exchange,
        currency=history.currency,
        latest_price=float(latest["Close"]),
        previous_price=float(previous["Close"]),
        absolute_change=change,
        percentage_change=float(change / previous["Close"] * 100),
        market_data_timestamp=history.frame.index[-1].isoformat(),
        delayed_notice="Yahoo Finance data may be delayed and is not guaranteed real-time.",
    )


@router.get("/{ticker}/overview", response_model=StockOverviewResponse)
def stock_overview(ticker: str, period: str = "6mo") -> StockOverviewResponse:
    return _overview(download_stock_history(ticker, period))


@router.get("/{ticker}/history", response_model=list[StockHistoryPoint])
def stock_history(ticker: str, period: str = Query(default="1y", pattern="^(6mo|1y|2y|5y|max)$")):
    history = download_stock_history(ticker, period)
    return [
        StockHistoryPoint(
            date=index.isoformat(),
            open=float(row["Open"]),
            high=float(row["High"]),
            low=float(row["Low"]),
            close=float(row["Close"]),
            adjusted_close=float(row["Adjusted Close"]),
            volume=float(row["Volume"]),
        )
        for index, row in history.frame.iterrows()
    ]


@router.get("/{ticker}/technical-indicators")
def technical_indicators(ticker: str, period: str = "1y") -> dict:
    history = download_stock_history(ticker, period)
    featured = calculate_technical_indicators(history.frame).dropna()
    return {
        "ticker": history.ticker,
        "timestamp": featured.index[-1].isoformat(),
        "indicators": featured.iloc[-1].to_dict(),
    }
