from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.core.logging.constant import (
    ERROR_INTERNAL_SERVER,
    EXCEPTION_TYPE,
    REQUEST_ID,
    REQUEST_ID_HEADER,
    UNHANDLED_EXCEPTION,
)


def register_exception_handlers(app: FastAPI) -> None:
    logger = get_logger("app.exception")

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, REQUEST_ID, None)
        log_payload = {EXCEPTION_TYPE: type(exc).__name__}
        if request_id:
            log_payload[REQUEST_ID] = request_id
        logger.exception(UNHANDLED_EXCEPTION, **log_payload)
        response = JSONResponse(
            status_code=500,
            content={"detail": ERROR_INTERNAL_SERVER, REQUEST_ID: request_id},
        )
        if request_id:
            response.headers[REQUEST_ID_HEADER] = request_id
        return response
