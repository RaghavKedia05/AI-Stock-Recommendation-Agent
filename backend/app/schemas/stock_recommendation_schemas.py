from typing import Literal

from pydantic import BaseModel, Field, model_validator


class AnalysisRequest(BaseModel):
    ticker: str = Field(min_length=1, max_length=15, examples=["AAPL"])
    period: Literal["6mo", "1y", "2y", "5y", "max"] = "2y"
    prediction_horizon: int = Field(default=5, ge=1, le=60)
    buy_threshold: float = Field(default=0.02, gt=0, le=0.5)
    sell_threshold: float = Field(default=-0.02, ge=-0.5, lt=0)

    @model_validator(mode="after")
    def validate_thresholds(self) -> "AnalysisRequest":
        if self.sell_threshold >= self.buy_threshold:
            raise ValueError("Sell threshold must be lower than buy threshold.")
        return self


class ProbabilityDistribution(BaseModel):
    BUY: float
    HOLD: float
    SELL: float


class RecommendationResponse(BaseModel):
    ticker: str
    company_name: str | None
    exchange: str | None
    currency: str | None
    latest_price: float
    previous_price: float
    absolute_change: float
    percentage_change: float
    recommendation: Literal["BUY", "HOLD", "SELL"]
    confidence: float
    probabilities: ProbabilityDistribution
    indicators: dict[str, float]
    prediction_horizon: int
    market_data_timestamp: str
    model_name: str
    model_version: str
    explanation: str
    risk_notice: str


class TrainingResponse(BaseModel):
    ticker: str
    selected_model: str
    model_version: str
    sample_counts: dict[str, int]
    validation_macro_f1: float
    test_metrics: dict
