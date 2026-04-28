from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.core.config import get_settings
from app.core.database import verify_database_connection
from app.core.logging.exception_handler import register_exception_handlers
from app.core.logging.middleware import RequestLoggingMiddleware
from app.core.middleware import (
    AllowedMethodsMiddleware,
    RateLimitMiddleware,
    RequestSizeLimitMiddleware,
    SecurityHeadersMiddleware,
    TenantHeaderMiddleware,
)
from app.user.apis.user_api import router as user_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    await verify_database_connection()
    yield


settings = get_settings()
is_dev = settings.environment == "dev"
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    openapi_url=f"{settings.api_prefix}/openapi.json",
    docs_url=f"{settings.api_prefix}/docs" if is_dev else None,
    redoc_url=f"{settings.api_prefix}/redoc" if is_dev else None,
    lifespan=lifespan,
)

app.add_middleware(TenantHeaderMiddleware, api_prefix=settings.api_prefix, enabled=settings.tenant_header_required)
app.add_middleware(
    AllowedMethodsMiddleware,
    api_prefix=settings.api_prefix,
    allowed_methods=settings.cors_allow_methods,
)
app.add_middleware(RequestSizeLimitMiddleware, max_request_size_bytes=settings.max_request_size_bytes)
if settings.rate_limit_enabled:
    app.add_middleware(
        RateLimitMiddleware,
        max_requests=settings.rate_limit_requests,
        window_seconds=settings.rate_limit_window_seconds,
    )
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.trusted_hosts)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)
register_exception_handlers(app)

api_router = APIRouter(prefix=settings.api_prefix)
api_router.include_router(user_router, prefix="/users", tags=["users"])


@api_router.get("/_health")
async def health() -> dict[str, str]:
    return {"status": "healthy", "message": "Backend is running"}


app.include_router(api_router)
