"""
GeoInsight AI — Backend FastAPI Application Entrypoint
AI-Powered Public Service Accessibility & Infrastructure Planning System
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.utils.config import APP_NAME, APP_VERSION, CORS_ORIGINS
from app.utils.logging import get_logger
from app.utils.errors import GeoInsightException

# Import Routers
from app.api.routes_location import router as location_router
from app.api.routes_osm import router as osm_router
from app.api.routes_upload import router as upload_router
from app.api.routes_validation import router as validation_router
from app.api.routes_grid import router as grid_router
from app.api.routes_accessibility import router as accessibility_router
from app.api.routes_shadow import router as shadow_router
from app.api.routes_population import router as population_router
from app.api.routes_land import router as land_router
from app.api.routes_recommendations import router as recommendations_router
from app.api.routes_ml import router as ml_router
from app.api.routes_explainability import router as explainability_router
from app.api.routes_scenarios import router as scenarios_router
from app.api.routes_reports import router as reports_router

logger = get_logger("main")

app = FastAPI(
    title=f"{APP_NAME} API",
    version=APP_VERSION,
    description="REST API for real-data GIS analysis, service shadow detection, and evidence-based infrastructure planning.",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS for React/Vite development and production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins in local dev to ensure smooth connection
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception Handler
@app.exception_handler(GeoInsightException)
async def geoinsight_exception_handler(request: Request, exc: GeoInsightException):
    logger.warning(f"Domain Exception on {request.url.path}: {exc.message}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.message, "details": exc.details, "path": request.url.path}
    )

# Mount Routers
app.include_router(location_router)
app.include_router(osm_router)
app.include_router(upload_router)
app.include_router(validation_router)
app.include_router(grid_router)
app.include_router(accessibility_router)
app.include_router(shadow_router)
app.include_router(population_router)
app.include_router(land_router)
app.include_router(recommendations_router)
app.include_router(ml_router)
app.include_router(explainability_router)
app.include_router(scenarios_router)
app.include_router(reports_router)

@app.get("/api/health")
def health_check():
    """Health check endpoint confirming API status."""
    return {
        "status": "healthy",
        "app": APP_NAME,
        "version": APP_VERSION,
        "engine": "GeoPandas + OSMnx + Scikit-Learn + FastAPI"
    }

@app.get("/")
def root():
    return {
        "message": f"Welcome to {APP_NAME} API. Access documentation at /docs",
        "version": APP_VERSION
    }
