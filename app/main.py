from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from pathlib import Path
import uvicorn
import time
import os

from app.core.db import AsyncDB
from app.api.v1.api import api_router
from app.log.logger import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    db_path = Path("app/core/linkedin_database.db")
    db = AsyncDB(
        path = db_path
    )

    await db.initialize()

    app.state.db = db

    yield

    await db.aclose()

app = FastAPI(
    title="Job Applier API",
    version="0.0.1",
    lifespan=lifespan
)

# CORS Middleware
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "").split(",")
if ALLOWED_ORIGINS == [""]:
    ALLOWED_ORIGINS = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Logging Middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    client_ip = request.client.host if request.client else "Unknown"
    
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    formatted_process_time = '{0:.2f}'.format(process_time)
    
    logger.info(f"Method={request.method} Path={request.url.path} IP={client_ip} "
                f"Status={response.status_code} Time={formatted_process_time}ms User-Agent={request.headers.get('user-agent', 'Unknown')}")
                
    return response

@app.get("/healthz")
def root():
    return {'status': 'healthy'}

app.include_router(api_router, prefix="/api/v1")

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000
    )