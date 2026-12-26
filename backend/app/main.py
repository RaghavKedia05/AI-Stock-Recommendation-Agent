from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.backtest_routes import router as backtest_router
from app.api.health_check_routes import router as health_router
from app.api.model_training_routes import router as model_router
from app.api.stock_market_data_routes import router as market_router
from app.api.stock_recommendation_routes import router as recommendation_router
from app.core.api_error_handlers import register_error_handlers
from app.core.application_settings import get_application_settings
from app.core.logging_configuration import configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    settings = get_application_settings()
    settings.model_directory.mkdir(parents=True, exist_ok=True)
    settings.data_cache_directory.mkdir(parents=True, exist_ok=True)
    yield


settings = get_application_settings()
app = FastAPI(title=settings.app_name, version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
register_error_handlers(app)
app.include_router(health_router, prefix="/api")
app.include_router(market_router, prefix="/api")
app.include_router(model_router, prefix="/api")
app.include_router(recommendation_router, prefix="/api")
app.include_router(backtest_router, prefix="/api")


@app.get("/", include_in_schema=False)
def root() -> dict[str, str]:
    return {"message": settings.app_name, "documentation": "/docs"}
