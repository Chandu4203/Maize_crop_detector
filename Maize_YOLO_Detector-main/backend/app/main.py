"""
FastAPI Main Application
Maize Leaf Disease Detection API
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi import HTTPException
from contextlib import asynccontextmanager
import time
from pathlib import Path

from app.config import settings
from app.database import init_db
from app.routes import detection_router, history_router
from app.services.yolo_service import yolo_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Startup and shutdown events
    """
    # Startup
    print("🚀 Starting Maize Leaf Disease Detection API...")
    print(f"📦 Model path: {settings.MODEL_PATH}")
    
    # Initialize database
    try:
        init_db()
        print("✅ Database initialized successfully!")
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
        print("⚠️  Continuing anyway - make sure to setup database manually")
    
    # Check if YOLO model is loaded
    if yolo_service.model is not None:
        print("✅ YOLO model loaded successfully!")
    else:
        print("⚠️  YOLO model not loaded - check model path")
    
    print(f"✅ API ready at http://localhost:8000")
    print(f"📚 API docs at http://localhost:8000/docs")
    
    yield
    
    # Shutdown
    print("🛑 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
    🌽 **Maize Leaf Disease Detection API**
    
    This API provides disease detection and severity analysis for maize leaf images using YOLOv8.
    
    ## Features
    
    * 📤 Upload maize leaf images
    * 🔍 Automatic disease detection using YOLOv8
    * 📊 Severity analysis (mild, moderate, severe)
    * 📝 Detection history and statistics
    * 🖼️ Annotated result images
    
    ## Endpoints
    
    * **Detection**: Upload and analyze images
    * **History**: View past detections
    * **Statistics**: Get disease and severity statistics
    * **Results**: Download annotated images
    
    ## Usage
    
    1. Upload an image using `/api/detect/upload`
    2. Receive detection results with severity analysis
    3. View/download annotated image
    4. Access history via `/api/history`
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add processing time to response headers"""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time * 1000, 2))
    return response


# Include routers
app.include_router(detection_router)
app.include_router(history_router)


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """API root endpoint"""
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "endpoints": {
            "upload": "/api/detect/upload",
            "history": "/api/history",
            "model_info": "/api/detect/model-info",
            "statistics": {
                "diseases": "/api/statistics/diseases",
                "severity": "/api/statistics/severity"
            }
        }
    }


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Check API health status"""
    model_loaded = yolo_service.model is not None
    
    return {
        "status": "healthy" if model_loaded else "degraded",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "database": "connected",
        "model_loaded": model_loaded,
        "model_path": str(settings.MODEL_PATH) if model_loaded else None
    }


# Image serving endpoints
@app.get("/api/results/{filename}", tags=["Images"])
async def get_result_image(filename: str):
    """Serve annotated result image"""
    file_path = settings.RESULTS_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Result image not found: {filename}"
        )
    
    return FileResponse(
        path=str(file_path),
        media_type="image/png",
        filename=filename
    )


@app.get("/api/uploads/{filename}", tags=["Images"])
async def get_upload_image(filename: str):
    """Serve original uploaded image"""
    file_path = settings.UPLOAD_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Upload image not found: {filename}"
        )
    
    return FileResponse(
        path=str(file_path),
        media_type="image/jpeg",
        filename=filename
    )


@app.get("/api/upload/{upload_id}/original-image", tags=["Images"])
async def get_upload_original_by_id(upload_id: int):
    """Serve original uploaded image by upload ID"""
    from app.database import SessionLocal
    from app import crud
    
    db = SessionLocal()
    try:
        upload = crud.get_upload(db, upload_id)
        if not upload:
            raise HTTPException(
                status_code=404,
                detail=f"Upload {upload_id} not found"
            )
        
        file_path = Path(upload.file_path)
        if not file_path.exists():
            raise HTTPException(
                status_code=404,
                detail="Original image file not found on disk"
            )
        
        return FileResponse(
            path=str(file_path),
            media_type="image/jpeg",
            filename=file_path.name
        )
    finally:
        db.close()


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={
            "status": "error",
            "message": "Endpoint not found",
            "path": str(request.url)
        }
    )


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc):
    """Handle 500 errors"""
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Internal server error",
            "detail": str(exc) if settings.DEBUG else "An error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
