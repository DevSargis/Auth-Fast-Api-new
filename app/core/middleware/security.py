import asyncio
import time
from secrets import token_urlsafe

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        nonce = token_urlsafe(16)
        request.state.csp_nonce = nonce
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-XSS-Protection"] = "0"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            f"script-src 'self' 'nonce-{nonce}'; "
            f"style-src 'self' 'nonce-{nonce}'; "
            "object-src 'none'; frame-ancestors 'none'; base-uri 'self'"
        )
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_request_size_bytes: int):
        super().__init__(app)
        self.max_request_size_bytes = max_request_size_bytes

    async def dispatch(self, request: Request, call_next):
        content_length = request.headers.get("content-length")
        if content_length is not None:
            if int(content_length) > self.max_request_size_bytes:
                return JSONResponse(status_code=413, content={"detail": "Request payload too large"})
        return await call_next(request)


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests: int, window_seconds: int):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.hits: dict[str, list[float]] = {}
        self.lock = asyncio.Lock()

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()
        async with self.lock:
            history = self.hits.get(client_ip, [])
            cutoff = now - self.window_seconds
            history = [t for t in history if t >= cutoff]
            if len(history) >= self.max_requests:
                return JSONResponse(status_code=429, content={"detail": "Too many requests"})
            history.append(now)
            self.hits[client_ip] = history
        return await call_next(request)


class TenantHeaderMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, api_prefix: str, enabled: bool):
        super().__init__(app)
        self.api_prefix = api_prefix
        self.enabled = enabled

    async def dispatch(self, request: Request, call_next):
        if not self.enabled:
            return await call_next(request)
        path = request.url.path
        if path == f"{self.api_prefix}/_health":
            return await call_next(request)
        if not path.startswith(self.api_prefix):
            return await call_next(request)
        tenant_id = request.headers.get("X-Tenant-Id")
        if not tenant_id:
            return JSONResponse(status_code=400, content={"detail": "Missing tenant header"})
        request.state.tenant_id = tenant_id
        return await call_next(request)


class AllowedMethodsMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, api_prefix: str, allowed_methods: list[str]):
        super().__init__(app)
        self.api_prefix = api_prefix
        self.allowed_methods = {method.upper() for method in allowed_methods}

    async def dispatch(self, request: Request, call_next):
        if not request.url.path.startswith(self.api_prefix):
            return await call_next(request)
        if request.method.upper() not in self.allowed_methods:
            return JSONResponse(status_code=405, content={"detail": "Method not allowed"})
        return await call_next(request)
