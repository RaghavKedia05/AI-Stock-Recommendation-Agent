# Project conventions

- Backend code lives in `backend/app`; run commands from `backend` unless noted.
- Frontend code lives in `frontend`; use npm and keep API calls in `src/services`.
- Use descriptive module and component names. Keep route handlers thin and typed.
- Market features must use current/past observations only. Future returns are targets only.
- Never commit `.env`, cached market data, trained model artifacts, coverage, or dependency folders.
- Backend validation: `python -m pytest`, `python -m ruff check app tests`.
- Frontend validation: `npm run lint`, `npm run test -- --run`, `npm run build`.
- Full local stack: `docker compose up --build`.
- Add deterministic tests for every data/ML behavior; mock yFinance at the network boundary.
- Before commits, review `git diff --check` and `git status --short`.

