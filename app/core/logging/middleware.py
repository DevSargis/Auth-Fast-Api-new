import time
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.logging import clear_context, get_logger
from app.core.logging.context import bind_context
from app.core.logging.constant import (
    DURATION_MS,
    METHOD,
    PATH,
    REQUEST_ID,
    REQUEST_ID_HEADER,
    REQUEST_COMPLETED,
    REQUEST_FAILED,
    REQUEST_STARTED,
    STATUS_CODE,
)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get(REQUEST_ID_HEADER) or str(uuid4())
        request.state.request_id = request_id
        bind_context(**{METHOD: request.method, PATH: request.url.path, REQUEST_ID: request_id})
        start = time.perf_counter()
        logger = get_logger("http.request")
        logger.info(REQUEST_STARTED)
        try:
            response = await call_next(request)
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            bind_context(**{STATUS_CODE: response.status_code, DURATION_MS: duration_ms})
            response.headers[REQUEST_ID_HEADER] = request_id
            logger.info(REQUEST_COMPLETED)
            return response
        except Exception:
            duration_ms = round((time.perf_counter() - start) * 1000, 2)
            bind_context(**{STATUS_CODE: 500, DURATION_MS: duration_ms})
            logger.exception(REQUEST_FAILED)
            raise
        finally:
            clear_context()
