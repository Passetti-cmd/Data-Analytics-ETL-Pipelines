"""
Intelligence Log Extractor - Main FastAPI application.
A professional data extraction API for portfolio demonstration.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import router
from app.api.stats import router as stats_router

# Initialize FastAPI app
app = FastAPI(
    title="Intelligence Log Extractor",
    description="""
    A professional international data extraction API that processes text files to extract:
    - **Dates** (multiple formats: dd/mm/yyyy, yyyy-mm-dd, dd.mm.yyyy, dd Month yyyy)
    - **Monetary Values** (R$ BRL, $ USD, € EUR, £ GBP, CHF) with locale-aware formatting
    - **Names** (Unicode support for accented names: João, Günther, François, Inês)
    
    Features:
    - Multi-language support (PT, EN, DE, FR, ES) with automatic locale detection
    - International currency formats (European: 1.500,50 €, US: $ 1,500.50, Swiss: 1'500.00 CHF)
    - Asynchronous processing with background tasks
    - RESTful API with automatic Swagger documentation
    - Type-safe data validation with Pydantic
    - Professional error handling
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: In production, specify actual origins for security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)
app.include_router(stats_router)


@app.get("/", tags=["root"])
async def root() -> dict:
    """
    Root endpoint with API information.
    
    Returns:
        API information and available endpoints
    """
    return {
        "message": "Welcome to Intelligence Log Extractor API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health"
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for unhandled errors.
    
    Args:
        request: The request object
        exc: The exception
        
    Returns:
        JSON error response
    """
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc),
            "path": str(request.url)
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

