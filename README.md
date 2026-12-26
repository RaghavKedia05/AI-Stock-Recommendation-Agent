# AI Stock Recommendation Agent

**Can a machine-learning model that says BUY, HOLD or SELL beat simply buying a stock and keeping it?** This web app trains one on real price history, then tests its advice on later days it never trained on.

![Dashboard](docs/images/dashboard.png)

## The answer

**Not in this test.** I ran six stocks over roughly the last nine months of a five-year history (8 April to 24 December 2026). The model beat buy-and-hold on none of them, and beat a simple set of hand-written rules on two.

| Stock | ML model | Simple rules | Buy and hold |
|---|---:|---:|---:|
| AAPL | -22.6% | +14.8% | **+32.6%** |
| MSFT | +23.3% | +10.0% | **+25.0%** |
| NVDA | -29.4% | **-6.0%** | -23.0% |
| TSLA | -19.5% | -31.7% | **+13.7%** |
| RELIANCE.NS | -16.8% | **+7.0%** | -7.7% |
| TCS.NS | -8.6% | **+14.8%** | -4.5% |

Returns include a 0.10% cost each time the position changes. Six stocks over one period is a small sample, so this does not show that the simple rules work either. The results were recorded on 26 December 2026, and running it again later will give different numbers.

![Backtest](docs/images/backtest.png)

## The problem

Stock tools often show a confident signal without showing whether following it would have made money. A model can also look good by accident if information from the future leaks into its training.

## How it works

1. **Get the data.** Download daily prices from Yahoo Finance for US or Indian stocks.
2. **Describe each day.** Calculate 23 indicators, such as moving averages, RSI and MACD, using only prices known by that day.
3. **Label the past.** BUY if the price rose more than 2% over the next five trading days, SELL if it fell more than 2%, otherwise HOLD.
4. **Train on the oldest 70%.** Compare Logistic Regression, Random Forest and Gradient Boosting.
5. **Choose on the next 15%.** Keep the model with the best macro F1 score, which treats all three labels equally.
6. **Test on the newest 15%.** Follow the signals from the next day onward, subtract trading costs, and compare with simple rules and buy-and-hold.

The dashboard then shows the signal, the model's confidence, the indicators behind it and the backtest. More detail: [methodology](docs/machine-learning-methodology.md) and [architecture](docs/system-architecture.md).

**Built with:** Python, FastAPI, pandas, scikit-learn, React, TypeScript, Recharts and Docker.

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
- `POST /api/backtests/run`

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

## Project structure

`backend/app/market_data` owns provider access and normalization; `backend/app/machine_learning` owns features, labels, evaluation, persistence, and prediction; `backend/app/api` is the HTTP boundary. `frontend/src/services` and `hooks` own remote state while focused components render the research workflow. `docs` holds architecture, methodology, and the progress log.

## Limitations

- The backtest leaves out dividends, taxes, price gaps and borrowing fees for SELL positions.
- It uses one train and test split. Retraining as time moves forward (walk-forward testing) would be a stronger check.
- The confidence figure is the model's own probability and has not been calibrated.
- Yahoo Finance is an unofficial source that can be delayed or unavailable.

This project is for learning and research. It is not financial advice.

## License

No license has been selected. Add one before redistribution.
