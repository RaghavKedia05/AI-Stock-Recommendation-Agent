# Development progress

## Phases 1–4 — complete

- Established full-stack structure, settings, logging, structured errors, CORS, health/readiness, and OpenAPI.
- Implemented validated yFinance downloads, OHLCV normalization, missing-data handling, and disk TTL caching.
- Implemented causal indicators, configurable labels, chronological splitting, three classifiers, genuine evaluation, persistence, compatibility checks, and recommendation explanations.
- Added deterministic unit and API coverage. External provider calls are mocked at API boundaries.

## Phase 5 — complete

- Built a responsive, dark financial research interface with typed requests, React Query state, search controls, real price/volume chart, indicator toggles, recommendation probability display, factor interpretations, model metrics, loading/empty/error states, and reduced-motion support.

## Phases 6–7 — complete

- Added Docker services and implementation-matched documentation.
- Backend: Ruff passed; Pytest passed 17/17 tests. Frontend: ESLint passed; Vitest passed 2/2 tests; TypeScript/Vite production build passed.
- Live smoke checks downloaded 125 AAPL observations for six months and completed a two-year recommendation API request with HTTP 200. The observed recommendation and metrics are intentionally not documented as permanent results because they change with market data.
- Production build reports a non-blocking 606 kB JavaScript chunk advisory.

## Phase 8: backtest

- Added a cost-aware backtest on unseen days, compared with simple rules and buy-and-hold, plus its dashboard panel.
- Fixed the error handlers, which passed status and body in the wrong order and turned readable API errors into crashes.
- Fixed cached requests losing the company name, exchange and currency.
- Backend: Pytest passed 26/26 tests. Frontend: Vitest passed 5/5 tests.

## Current limitations

- Yahoo Finance may be delayed or unavailable and symbol search uses curated suggestions.
- Model probabilities are not calibrated. Training occurs synchronously and artifacts are single-node/file-backed.
- The backtest uses a single train/test split. Walk-forward retraining is not implemented.
