"""Main application entry point."""
import uvicorn
import httpx
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from apscheduler.triggers.interval import IntervalTrigger

from app.core.config import settings
from app.core.database import init_db
from app.api.routes import router as api_router
from app.services.scheduler import get_scheduler


async def keep_alive():
    """Ping self to keep Heroku dyno awake."""
    try:
        # Only ping if running on Heroku (PORT env var is set by Heroku)
        import os
        if os.getenv('PORT'):
            async with httpx.AsyncClient() as client:
                await client.get(f"http://0.0.0.0:{settings.port}/health", timeout=10)
                print("✓ Keep-alive ping sent")
    except Exception as e:
        print(f"Keep-alive ping failed: {e}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events."""
    # Startup
    print("Starting Candlestick Notifier Service...")

    # Initialize database
    print("Initializing database...")
    init_db()

    # Start scheduler
    print("Starting notification scheduler...")
    scheduler = get_scheduler()
    scheduler.start()

    # Add keep-alive job for Heroku (ping every 25 minutes)
    import os
    if os.getenv('PORT'):
        scheduler.scheduler.add_job(
            keep_alive,
            trigger=IntervalTrigger(minutes=25),
            id='keep_alive',
            name='Keep Heroku Dyno Awake',
            replace_existing=True
        )
        print("✓ Keep-alive job scheduled (every 25 minutes)")

    # Load all active notifications
    print("Loading active notifications...")
    scheduler.reload_all_notifications()

    print("✓ Service started successfully!")
    print(f"Web UI available at: http://{settings.host}:{settings.port}")

    yield

    # Shutdown
    print("\nStopping Candlestick Notifier Service...")
    scheduler.stop()
    print("✓ Service stopped")


# Create FastAPI app
app = FastAPI(
    title="Candlestick Notifier Service",
    description="Automated candlestick pattern detection and Telegram notifications",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include API routes
app.include_router(api_router, prefix="/api")


@app.get("/")
async def root():
    """Serve the main web UI."""
    return FileResponse("app/static/index.html")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "candlestick-notifier",
        "version": "1.0.0"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )
