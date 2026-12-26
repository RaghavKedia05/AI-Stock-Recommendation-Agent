from fastapi import APIRouter

from app.machine_learning.backtest_signals import backtest_on_unseen_days
from app.machine_learning.calculate_technical_indicators import calculate_technical_indicators
from app.machine_learning.create_recommendation_labels import LabelConfiguration
from app.machine_learning.load_or_train_model import load_or_train_model
from app.market_data.download_stock_history import download_stock_history
from app.schemas.backtest_schemas import BacktestRequest, BacktestResponse, EquityPoint, StrategySummary

router = APIRouter(prefix="/backtests", tags=["backtests"])


@router.post("/run", response_model=BacktestResponse)
def run_stock_backtest(request: BacktestRequest) -> BacktestResponse:
    history = download_stock_history(request.ticker, request.period)
    featured = calculate_technical_indicators(history.frame)
    configuration = LabelConfiguration(request.prediction_horizon, request.buy_threshold, request.sell_threshold)
    model, metadata = load_or_train_model(featured, configuration, history.ticker)
    results = backtest_on_unseen_days(model, metadata, featured, request.cost_bps)
    dates = results["model"].equity.index
    return BacktestResponse(
        ticker=history.ticker,
        model_name=metadata["model_name"],
        start_date=dates[0].date().isoformat(),
        end_date=dates[-1].date().isoformat(),
        trading_days=len(dates),
        cost_bps=request.cost_bps,
        strategies={
            name: StrategySummary(
                total_return=result.total_return,
                max_drawdown=result.max_drawdown,
                sharpe_ratio=result.sharpe_ratio,
                trades=result.trades,
            )
            for name, result in results.items()
        },
        equity=[
            EquityPoint(
                date=date.date().isoformat(),
                **{name: float(result.equity.loc[date]) for name, result in results.items()},
            )
            for date in dates
        ],
    )
