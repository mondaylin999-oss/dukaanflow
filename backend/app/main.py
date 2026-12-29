import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api import ai, auth, customers, dashboard, inventory, orders, payments, reminders, settings
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("dukaanflow")

app_settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{app_settings.rate_limit_per_minute}/minute"])

app = FastAPI(
    title="DukaanFlow API",
    description="AI operating assistant for small businesses",
    version="1.0.0",
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=app_settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_error(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s", request.url.path)
    return JSONResponse(status_code=500, content={"detail": "An unexpected error occurred"})


@app.on_event("startup")
def on_startup():
    if app_settings.app_env == "test":
        logger.info("Skipping startup database work in test environment")
        return
    Base.metadata.create_all(bind=engine)
    if app_settings.seed_demo_data:
        from scripts.seed import seed_if_needed

        seed_if_needed()
    logger.info("DukaanFlow started in %s assistant mode", app_settings.assistant_mode)


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "app": app_settings.app_name,
        "assistant_mode": app_settings.assistant_mode,
        "assistant_label": app_settings.assistant_mode_label,
    }


app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(customers.router)
app.include_router(inventory.router)
app.include_router(orders.router)
app.include_router(payments.router)
app.include_router(reminders.router)
app.include_router(ai.router)
app.include_router(settings.router)
