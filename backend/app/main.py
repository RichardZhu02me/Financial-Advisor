from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.container import init_modules
from app.core.database import init_db
import app.modules.portfolio.models  # noqa: F401 — register models with Base.metadata
import app.auth.models  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    init_modules()
    yield


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}


from app.api.v1.router import api_v1_router
app.include_router(api_v1_router, prefix="/api/v1")

from app.auth.router import router as auth_router
app.include_router(auth_router, prefix="/api/v1")
