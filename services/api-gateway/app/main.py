"""API Gateway - routing, JWT validation, rate limiting."""

from contextlib import asynccontextmanager

import httpx
import redis.asyncio as redis
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app

from rcpm_common.auth import decode_token
from rcpm_common.config import get_settings
from rcpm_common.logging import setup_logging

settings = get_settings()

SERVICE_ROUTES = {
    "/auth": settings.auth_service_url,
    "/projects": settings.boq_service_url,
    "/warehouses": settings.inventory_service_url,
    "/materials": settings.inventory_service_url,
    "/inventory": settings.inventory_service_url,
    "/ai": settings.ai_service_url,
    "/analytics": settings.analytics_service_url,
    "/ws": settings.worklog_service_url,
}

WORKLOG_PREFIXES = ("/projects/",)
redis_client: redis.Redis | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global redis_client
    setup_logging("api-gateway", settings.debug)
    import os

    skip_redis = os.getenv("SKIP_REDIS", "").lower() in ("1", "true", "yes")
    if skip_redis:
        redis_client = None
    else:
        try:
            redis_client = redis.from_url(settings.redis_url)
            await redis_client.ping()
        except Exception:
            redis_client = None
    yield
    if redis_client:
        await redis_client.close()


app = FastAPI(title="TPT Work - API Gateway (Tấn Phúc Tiến)", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/metrics", make_asgi_app())


def resolve_service(path: str) -> str | None:
    if path.startswith("/auth"):
        return SERVICE_ROUTES["/auth"]
    if path.startswith("/ai"):
        return SERVICE_ROUTES["/ai"]
    if path.startswith("/analytics"):
        return SERVICE_ROUTES["/analytics"]
    if path.startswith("/warehouses") or path.startswith("/materials") or path.startswith("/inventory"):
        return SERVICE_ROUTES["/inventory"]
    if "/worklogs" in path or path.startswith("/ws"):
        return SERVICE_ROUTES.get("/ws", "http://worklog-service:8003")
    if path.startswith("/projects"):
        if "/worklogs" in path or "/ws" in path:
            return "http://worklog-service:8003"
        return SERVICE_ROUTES["/projects"]
    return None


PUBLIC_PATHS = {"/auth/login", "/auth/register", "/health", "/docs", "/openapi.json", "/redoc"}


async def check_rate_limit(client_ip: str) -> bool:
    if not redis_client:
        return True
    key = f"rate:{client_ip}"
    count = await redis_client.incr(key)
    if count == 1:
        await redis_client.expire(key, 60)
    return count <= 100


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "api-gateway"}


def is_public_path(path: str) -> bool:
    if path in PUBLIC_PATHS:
        return True
    return path.startswith("/auth/login") or path.startswith("/auth/register")


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy(request: Request, path: str):
    """Proxy API calls. OPTIONS handled by CORSMiddleware (do not forward)."""
    full_path = f"/{path}"
    if request.url.query:
        full_path += f"?{request.url.query}"

    if not is_public_path(full_path):
        auth = request.headers.get("Authorization")
        if not auth:
            return JSONResponse(status_code=401, content={"detail": "Missing authorization"})
        try:
            decode_token(auth.replace("Bearer ", ""))
        except Exception:
            return JSONResponse(status_code=401, content={"detail": "Invalid token"})

    client_ip = request.client.host if request.client else "unknown"
    if not await check_rate_limit(client_ip):
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded"})

    service_url = resolve_service(full_path)
    if not service_url:
        return JSONResponse(status_code=404, content={"detail": "Route not found"})

    target_url = f"{service_url}{full_path}"
    body = await request.body()
    headers = {k: v for k, v in request.headers.items() if k.lower() not in ("host", "content-length")}

    async with httpx.AsyncClient(timeout=300.0) as client:
        resp = await client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
        )

    return Response(
        content=resp.content,
        status_code=resp.status_code,
        headers=dict(resp.headers),
        media_type=resp.headers.get("content-type"),
    )
