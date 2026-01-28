from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from .routes import router as api_router
from ..config import settings

app = FastAPI(
    title="Ignisfer Lead Automation API",
    description="API for unsubscribe and webhook handling",
    version="1.0.0"
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "Ignisfer Lead Automation API"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}