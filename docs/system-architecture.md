# System architecture

The browser calls a typed FastAPI HTTP boundary. Route modules validate requests and delegate to market-data and machine-learning modules. `yfinance` is isolated behind `download_stock_history`; normalized frames are cached on disk with a 15-minute default TTL. The pipeline calculates causal indicators, creates future-return targets only for training, performs chronological train/validation/test splits, compares classifiers, and writes the winning estimator plus readable metadata. Recommendations load only compatible artifacts and are derived from the latest complete feature row.

```text
React + React Query → FastAPI/Pydantic → yFinance + TTL cache
                              ↓
                  feature and target pipeline
                              ↓
       sklearn candidates → validation selection → test report
                              ↓
                     Joblib + JSON metadata
```

The service is intentionally single-node and file-backed for portfolio/local use. Production scale would move downloads and training to queued workers and artifacts to versioned object storage.

