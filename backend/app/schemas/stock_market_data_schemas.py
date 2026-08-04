from pydantic import BaseModel


class StockHistoryPoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    adjusted_close: float
    volume: float


class StockOverviewResponse(BaseModel):
    ticker: str
    company_name: str | None
    exchange: str | None
    currency: str | None
    latest_price: float
    previous_price: float
    absolute_change: float
    percentage_change: float
    market_data_timestamp: str
    delayed_notice: str
