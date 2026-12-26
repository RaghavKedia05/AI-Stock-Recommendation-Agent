from pydantic import BaseModel, Field

from app.schemas.stock_recommendation_schemas import AnalysisRequest


class BacktestRequest(AnalysisRequest):
    cost_bps: float = Field(default=10, ge=0, le=500, description="Cost per position change; 10 means 0.10%.")


class StrategySummary(BaseModel):
    total_return: float
    max_drawdown: float
    sharpe_ratio: float
    trades: int


class EquityPoint(BaseModel):
    date: str
    model: float
    rules: float
    buy_and_hold: float


class BacktestResponse(BaseModel):
    ticker: str
    model_name: str
    start_date: str
    end_date: str
    trading_days: int
    cost_bps: float
    strategies: dict[str, StrategySummary]
    equity: list[EquityPoint]
