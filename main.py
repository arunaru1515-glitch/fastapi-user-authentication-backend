from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from core.database import engine, Base
from core.config import settings
from core.logger import logger
from routes.auth import router as auth_router
import time

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    logger.info(f"{request.method} {request.url.path} - {response.status_code} - {duration:.2f}s")
    return response

# Create tables on startup
Base.metadata.create_all(bind=engine)
app.include_router(auth_router)

# Health check API
@app.get("/health")
def health_check():
    logger.info("Health check called")
    return {"status": "ok"}

# Version API
@app.get("/version")
def get_version():
    return {"version": settings.APP_VERSION}