# AI Stock Recommendation Agent

A full-stack financial research application that downloads real historical data from Yahoo Finance, engineers causal technical features, trains and compares three classifiers, and presents BUY, HOLD, or SELL estimates in an information-dense React dashboard.

> This application is intended solely for educational and research purposes. Its outputs are based on historical market data and machine-learning estimates and should not be considered financial advice. Market conditions can change, predictions may be incorrect, and past performance does not guarantee future results.

## Features

- US and Indian symbols including `AAPL`, `MSFT`, `NVDA`, `TSLA`, `RELIANCE.NS`, and `TCS.NS`
- Normalized OHLCV history with TTL caching and explicit delayed-data notice
- 23 causal technical features, configurable five-session/+2%/−2% default labels
- Logistic Regression, Random Forest, and Gradient Boosting comparison
- Chronological 70/15/15 evaluation; validation macro F1 selects the model
- Joblib estimator and human-readable JSON metadata persistence
- Typed FastAPI routes, OpenAPI, structured errors, CORS, health/readiness
- Responsive React/TypeScript dashboard with real API data and Recharts visualization
- Deterministic Pytest suite and containerized local stack

## Architecture and methodology

See [system architecture](docs/system-architecture.md) and [machine-learning methodology](docs/machine-learning-methodology.md). The central leakage rule is simple: future returns create training targets only and never enter the feature contract. Scalers fit on training observations only. Validation and testing always occur later in time.

## Local installation

Prerequisites: Python 3.11+, Node.js 20+, and npm.

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env  # Windows; use cp elsewhere
uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

Open `http://localhost:5173`; Swagger is at `http://localhost:8000/docs`.

## Docker

```bash
docker compose up --build
```

Dashboard: `http://localhost:8080`; API: `http://localhost:8000`.

## API

- `GET /api/health` and `GET /api/ready`
- `GET /api/stocks/search?query=AAP`
- `GET /api/stocks/{ticker}/overview?period=6mo`
- `GET /api/stocks/{ticker}/history?period=1y`
- `GET /api/stocks/{ticker}/technical-indicators?period=1y`
- `POST /api/models/train`
- `GET /api/models/performance`
- `POST /api/recommendations/generate`

Example body for training or recommendation generation:

```json
{"ticker":"AAPL","period":"2y","prediction_horizon":5,"buy_threshold":0.02,"sell_threshold":-0.02}
```

The first recommendation for a symbol/configuration trains a model synchronously. Values and metrics shown in the UI come from the API; none are hardcoded.

## Validation

```bash
cd backend
python -m pytest
python -m ruff check app tests

cd ../frontend
npm run lint
npm run test -- --run
npm run build
```

## Environment variables

Backend: `CORS_ORIGINS`, `MARKET_DATA_CACHE_TTL_SECONDS`, `MARKET_DATA_TIMEOUT_SECONDS`, `MODEL_DIRECTORY`, and `DATA_CACHE_DIRECTORY`. Frontend: `VITE_API_BASE_URL`. Copy the supplied examples; never commit `.env`.

## Screenshots

Add verified screenshots after running the application with live provider access. No static mock screenshot is presented as a working result.

## Project structure

`backend/app/market_data` owns provider access and normalization; `backend/app/machine_learning` owns features, labels, evaluation, persistence, and prediction; `backend/app/api` is the HTTP boundary. `frontend/src/services` and `hooks` own remote state while focused components render the research workflow. `docs` holds architecture, methodology, and the progress log.

## Known limitations and future work

Yahoo Finance is an unofficial, possibly delayed source and may change or throttle access. Company metadata is optional. Models are per latest trained symbol/configuration, uncalibrated, and are not a portfolio optimizer. Training is synchronous. Next steps include queued training, versioned multi-symbol artifacts, probability calibration, provider observability, and a strict walk-forward backtest with transaction costs.

## License

No license has been selected. Add one before redistribution.
