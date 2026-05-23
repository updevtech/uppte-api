from asyncio import Lock, Semaphore
from collections import defaultdict, deque
from time import monotonic

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.types import ASGIApp


class TrafficGuardMiddleware(BaseHTTPMiddleware):
    def __init__(
        self,
        app: ASGIApp,
        *,
        max_requests_per_minute: int,
        max_concurrent_requests: int,
    ) -> None:
        super().__init__(app)
        self.max_requests_per_minute = max_requests_per_minute
        self.window_seconds = 60
        self.attempts: dict[str, deque[float]] = defaultdict(deque)
        self.lock = Lock()
        self.semaphore = Semaphore(max_concurrent_requests)

    async def dispatch(self, request: Request, call_next) -> Response:
        if request.url.path == "/health":
            return await call_next(request)

        client_key = self._client_key(request)
        now = monotonic()

        async with self.lock:
            bucket = self.attempts[client_key]
            while bucket and now - bucket[0] > self.window_seconds:
                bucket.popleft()

            if len(bucket) >= self.max_requests_per_minute:
                return JSONResponse(
                    {"detail": "Muitas requisicoes. Tente novamente em alguns minutos."},
                    status_code=429,
                )

            bucket.append(now)

        if self.semaphore.locked():
            return JSONResponse(
                {"detail": "Servico temporariamente ocupado. Tente novamente em instantes."},
                status_code=503,
            )

        await self.semaphore.acquire()
        try:
            return await call_next(request)
        finally:
            self.semaphore.release()

    @staticmethod
    def _client_key(request: Request) -> str:
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        return request.client.host if request.client else "unknown"
