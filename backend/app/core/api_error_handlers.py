import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class ApplicationError(Exception):
    def __init__(self, message: str, code: str = "application_error", status_code: int = 400):
        self.message = message
        self.code = code
        self.status_code = status_code


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(ApplicationError)
    async def handle_application_error(_: Request, error: ApplicationError) -> JSONResponse:
        return JSONResponse(error.status_code, {"error": {"code": error.code, "message": error.message}})

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, error: Exception) -> JSONResponse:
        logger.exception("Unhandled request error", exc_info=error)
        return JSONResponse(500, {"error": {"code": "internal_error", "message": "An unexpected error occurred."}})
