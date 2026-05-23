from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.common.traffic_guard import TrafficGuardMiddleware
from app.core.config import settings
from app.modules.appointments.router import router as appointments_router
from app.modules.auth.router import router as auth_router
from app.modules.branches.router import router as branches_router
from app.modules.companies.router import router as companies_router
from app.modules.customers.router import router as customers_router
from app.modules.finance.router import router as finance_router
from app.modules.orders.router import router as orders_router
from app.modules.pets.router import router as pets_router
from app.modules.products.router import router as products_router
from app.modules.professionals.router import router as professionals_router
from app.modules.profile.router import router as profile_router
from app.modules.recurrences.router import router as recurrences_router
from app.modules.services.router import router as services_router
from app.modules.users.router import router as users_router


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name, debug=settings.debug)

    app.add_middleware(
        TrafficGuardMiddleware,
        max_requests_per_minute=settings.global_rate_limit_per_minute,
        max_concurrent_requests=settings.max_concurrent_requests,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def security_headers(request: Request, call_next: BaseHTTPMiddleware) -> Response:
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": settings.app_name}

    app.include_router(auth_router, prefix=settings.api_prefix)
    app.include_router(profile_router, prefix=settings.api_prefix)
    app.include_router(users_router, prefix=settings.api_prefix)
    app.include_router(companies_router, prefix=settings.api_prefix)
    app.include_router(branches_router, prefix=settings.api_prefix)
    app.include_router(customers_router, prefix=settings.api_prefix)
    app.include_router(pets_router, prefix=settings.api_prefix)
    app.include_router(products_router, prefix=settings.api_prefix)
    app.include_router(services_router, prefix=settings.api_prefix)
    app.include_router(professionals_router, prefix=settings.api_prefix)
    app.include_router(appointments_router, prefix=settings.api_prefix)
    app.include_router(orders_router, prefix=settings.api_prefix)
    app.include_router(recurrences_router, prefix=settings.api_prefix)
    app.include_router(finance_router, prefix=settings.api_prefix)

    return app


app = create_app()
