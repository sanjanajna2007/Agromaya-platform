from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from .config import CORS_ORIGINS
from .routers import auth, company, farmer, panchayat
from .seed import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # creates tables and seeds demo data on the very first start
    yield


app = FastAPI(title="AGROMAYA API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

for r in (auth.router, farmer.router, company.router, panchayat.router):
    app.include_router(r, prefix="/api")


@app.get("/api/health", tags=["health"])
def health():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse("/docs")
