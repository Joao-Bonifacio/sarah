# apps/ai-engine/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

from app.config import settings
from app.models import HealthResponse
from app.api.routes import stt, llm, tts

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Sarah AI Engine",
    description="AI services for Sarah voice assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Register API routes
app.include_router(stt.router, prefix="/api")
app.include_router(llm.router, prefix="/api")
app.include_router(tts.router, prefix="/api")

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        models={
            "whisper": "not_loaded",
            "ollama": "not_loaded",
            "tts": "not_loaded"
        }
    )

@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Sarah AI Engine API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
