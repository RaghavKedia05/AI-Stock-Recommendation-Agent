from fastapi import APIRouter

from app.core.application_settings import get_application_settings
from app.machine_learning.calculate_technical_indicators import calculate_technical_indicators
from app.machine_learning.create_recommendation_labels import LabelConfiguration, create_recommendation_labels
from app.machine_learning.save_trained_model import load_trained_model, save_trained_model
from app.machine_learning.train_recommendation_models import train_and_compare_models
from app.market_data.download_stock_history import download_stock_history
from app.schemas.stock_recommendation_schemas import AnalysisRequest, TrainingResponse

router = APIRouter(prefix="/models", tags=["models"])


@router.post("/train", response_model=TrainingResponse)
def train_model(request: AnalysisRequest) -> TrainingResponse:
    history = download_stock_history(request.ticker, request.period)
    configuration = LabelConfiguration(request.prediction_horizon, request.buy_threshold, request.sell_threshold)
    labeled = create_recommendation_labels(calculate_technical_indicators(history.frame), configuration)
    model, metadata = train_and_compare_models(labeled, configuration, history.ticker)
    save_trained_model(model, metadata, get_application_settings().model_directory)
    validation = metadata["candidate_validation_metrics"][metadata["model_name"]]
    return TrainingResponse(
        ticker=history.ticker,
        selected_model=metadata["model_name"],
        model_version=metadata["model_version"],
        sample_counts=metadata["sample_counts"],
        validation_macro_f1=validation["macro_f1"],
        test_metrics=metadata["test_metrics"],
    )


@router.get("/performance")
def model_performance() -> dict:
    _, metadata = load_trained_model(get_application_settings().model_directory)
    return metadata
