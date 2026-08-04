from fastapi import APIRouter

from app.core.application_settings import get_application_settings
from app.machine_learning.calculate_technical_indicators import calculate_technical_indicators
from app.machine_learning.create_recommendation_labels import LabelConfiguration, create_recommendation_labels
from app.machine_learning.generate_stock_recommendation import generate_prediction
from app.machine_learning.save_trained_model import load_trained_model, save_trained_model
from app.machine_learning.train_recommendation_models import train_and_compare_models
from app.market_data.download_stock_history import download_stock_history
from app.schemas.stock_recommendation_schemas import AnalysisRequest, RecommendationResponse

router = APIRouter(prefix="/recommendations", tags=["recommendations"])
RISK_NOTICE = (
    "This estimate is uncertain, is not financial advice, and does not guarantee prediction correctness or returns."
)


@router.post("/generate", response_model=RecommendationResponse)
def generate_recommendation(request: AnalysisRequest) -> RecommendationResponse:
    history = download_stock_history(request.ticker, request.period)
    featured = calculate_technical_indicators(history.frame)
    settings = get_application_settings()
    try:
        model, metadata = load_trained_model(settings.model_directory)
        compatible = (
            metadata.get("ticker") == history.ticker
            and metadata.get("prediction_horizon") == request.prediction_horizon
            and metadata.get("buy_threshold") == request.buy_threshold
            and metadata.get("sell_threshold") == request.sell_threshold
        )
        if not compatible:
            raise FileNotFoundError
    except FileNotFoundError:
        configuration = LabelConfiguration(request.prediction_horizon, request.buy_threshold, request.sell_threshold)
        labeled = create_recommendation_labels(featured, configuration)
        model, metadata = train_and_compare_models(labeled, configuration, history.ticker)
        save_trained_model(model, metadata, settings.model_directory)
    result = generate_prediction(model, metadata, featured)
    latest, previous = history.frame.iloc[-1], history.frame.iloc[-2]
    change = float(latest["Close"] - previous["Close"])
    return RecommendationResponse(
        ticker=history.ticker,
        company_name=history.company_name,
        exchange=history.exchange,
        currency=history.currency,
        latest_price=float(latest["Close"]),
        previous_price=float(previous["Close"]),
        absolute_change=change,
        percentage_change=float(change / previous["Close"] * 100),
        prediction_horizon=request.prediction_horizon,
        market_data_timestamp=history.frame.index[-1].isoformat(),
        model_name=metadata["model_name"],
        model_version=metadata["model_version"],
        risk_notice=RISK_NOTICE,
        **result,
    )
