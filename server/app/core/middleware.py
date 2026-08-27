import asyncio
import base64
import hmac
import logging
import time
import uuid
from collections import defaultdict, deque
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import Settings

logger = logging.getLogger(__name__)
CallNext = Callable[[Request], Awaitable[Response]]


class ProductionSecurityMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, settings: Settings) -> None:
        super().__init__(app)
        self._settings = settings

    async def dispatch(self, request: Request, call_next: CallNext) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))[:128]
        started = time.perf_counter()

        if (
            self._settings.is_production
            and self._settings.basic_auth_enabled
            and request.url.path != f"{self._settings.api_prefix}/health"
        ):
            unauthorized = self._check_basic_auth(request)
            if unauthorized:
                unauthorized.headers["X-Request-ID"] = request_id
                return unauthorized

        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        if self._settings.is_production:
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; script-src 'self'; style-src 'self' https://fonts.googleapis.com 'unsafe-inline'; "
                "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; "
                "object-src 'none'; base-uri 'self'; frame-ancestors 'none'"
            )
            if request.url.path.startswith("/assets/"):
                response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
            elif request.url.path.startswith(self._settings.api_prefix):
                response.headers["Cache-Control"] = "no-store"
            else:
                response.headers["Cache-Control"] = "no-cache"
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        logger.info(
            "request method=%s path=%s status=%s duration_ms=%s request_id=%s",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
            request_id,
        )
        return response

    def _check_basic_auth(self, request: Request) -> JSONResponse | None:
        authorization = request.headers.get("Authorization", "")
        if authorization.startswith("Basic "):
            try:
                decoded = base64.b64decode(authorization[6:], validate=True).decode("utf-8")
                username, password = decoded.split(":", 1)
                valid = hmac.compare_digest(username, self._settings.basic_auth_username) and hmac.compare_digest(
                    password, self._settings.basic_auth_password
                )
                if valid:
                    return None
            except (ValueError, UnicodeDecodeError):
                pass
        return JSONResponse(
            status_code=401,
            content={"code": "authentication_required", "message": "Valid credentials are required."},
            headers={"WWW-Authenticate": 'Basic realm="SupplyLens", charset="UTF-8"'},
        )


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, settings: Settings) -> None:
        super().__init__(app)
        self._limit = settings.rate_limit_requests
        self._window = settings.rate_limit_window_seconds
        self._api_prefix = settings.api_prefix
        self._requests: dict[str, deque[float]] = defaultdict(deque)
        self._lock = asyncio.Lock()

    async def dispatch(self, request: Request, call_next: CallNext) -> Response:
        if not request.url.path.startswith(self._api_prefix) or request.url.path.endswith("/health"):
            return await call_next(request)
        client = request.client.host if request.client else "unknown"
        now = time.monotonic()
        async with self._lock:
            history = self._requests[client]
            while history and history[0] <= now - self._window:
                history.popleft()
            if len(history) >= self._limit:
                retry_after = max(1, int(self._window - (now - history[0])))
                return JSONResponse(
                    status_code=429,
                    content={"code": "rate_limit_exceeded", "message": "Too many requests. Please retry shortly."},
                    headers={"Retry-After": str(retry_after)},
                )
            history.append(now)
            if len(self._requests) > 10_000:
                self._requests = defaultdict(deque, {client: history})
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(self._limit)
        response.headers["X-RateLimit-Remaining"] = str(max(0, self._limit - len(history)))
        return response
