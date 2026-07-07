"""DriveAssist - On-Demand Driver Booking System.

Main FastAPI application entry point.
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
import os

from backend.routers import auth, users, drivers, admin, bookings

# Create FastAPI app
app = FastAPI(
    title="DriveAssist",
    description="On-Demand Driver Booking System - Book professional drivers for your vehicle",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Include API routers
app.include_router(auth.router, prefix="/api")
app.include_router(users.router, prefix="/api")
app.include_router(drivers.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(bookings.router, prefix="/api")


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "DriveAssist API is running"}


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main HTML page."""
    index_path = os.path.join(os.path.dirname(__file__), "frontend", "index.html")
    if os.path.exists(index_path):
        with open(index_path, 'r') as f:
            return f.read()
    return HTMLResponse(content="<h1>DriveAssist</h1><p>Frontend not found</p>", status_code=200)


@app.get("/{path:path}", response_class=HTMLResponse)
async def serve_spa(path: str, request: Request):
    """Serve the SPA for all routes."""
    if path.startswith("api/") or path.startswith("static/"):
        return HTMLResponse(content="Not found", status_code=404)

    index_path = os.path.join(os.path.dirname(__file__), "frontend", "index.html")
    if os.path.exists(index_path):
        with open(index_path, 'r') as f:
            return f.read()
    return HTMLResponse(content="<h1>DriveAssist</h1><p>Page not found</p>", status_code=404)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
