from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from pathlib import Path

from app import __version__
from app.api.v1.router import router as v1_router
from app.core.config import get_settings
from app.core.database import engine
from app.core.logging import get_logger, setup_logging
from app.jobs.scheduler import setup_scheduler, shutdown_scheduler
from app.schemas import HealthResponse

settings = get_settings()
setup_logging(settings.debug)
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("starting_app", env=settings.app_env)
    setup_scheduler()
    yield
    shutdown_scheduler()
    await engine.dispose()
    logger.info("shutdown_app")


app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description="Cross-border e-commerce product selection and trend analysis",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["health"])
async def health_check():
    return HealthResponse(status="ok", version=__version__)


app.include_router(v1_router, prefix=settings.api_prefix)

static_dir = Path(__file__).resolve().parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
