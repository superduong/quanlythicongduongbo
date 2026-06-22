from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from rcpm_common.config import get_settings
from rcpm_common.logging import setup_logging

from app.routers import boq, health


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging("boq-service", get_settings().debug)
    yield


app = FastAPI(title="TPT Work - BOQ Service", version="1.0.0", lifespan=lifespan)

settings = get_settings()
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["health"])
app.include_router(boq.router, prefix="/projects", tags=["boq"])
app.mount("/metrics", make_asgi_app())
