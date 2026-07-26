"""
Disease Detection API Routes
"""
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, Form
from fastapi.responses import JSONResponse, FileResponse
from sqlalchemy.orm import Session
from typing import Optional
from pathlib import Path
import time

from app.database import get_db
from app import crud, schemas
from app.services.yolo_service import yolo_service
from app.services.severity_service import severity_service
from app.utils.image_utils import (
    save_upload_file,
    get_image_dimensions,
    validate_image_file,
    generate_unique_filename
)
from app.config import settings

router = APIRouter(prefix="/api/detect", tags=["Detection"])

# Map YOLO model output names to database disease names
# This ensures model predictions match exactly with pre-seeded disease names
DISEASE_NAME_MAPPING = {
    "Blight": "Blight",              # Keep as-is (exact match now)
    "Common rust": "Common Rust",    # Fix case: model lowercase → DB uppercase
    "Gray Leaf Spot": "Gray Leaf Spot",  # Already matches
    "Healthy": "Healthy"             # Already matches
}


@router.post("/upload", response_model=schemas.AnalysisResponse)
async def detect_disease(
    file: UploadFile = File(..., description="Maize leaf image file"),
    user_id: Optional[str] = Form(None, description="User identifier"),
    location: Optional[str] = Form(None, description="Farm location"),
    notes: Optional[str] = Form(None, description="Additional notes"),
    db: Session = Depends(get_db)
):
    """
    Upload maize leaf image and detect disease
    
    This endpoint:
    1. Validates and saves the uploaded image
    2. Runs YOLO model inference
    3. Calculates disease severity
    4. Stores results in database
    5. Returns detection results with annotated image
    """
    
    # Validate file type
    if not validate_image_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    
    # Check file size
    file_content = await file.read()
    if len(file_content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB"
        )
    
    try:
        # Save uploaded file
        saved_filename, file_path = save_upload_file(file_content, file.filename)
        
        # Get image dimensions
        width, height = get_image_dimensions(file_path)
        
        # Create upload record
        upload_data = schemas.UploadCreate(
            original_filename=file.filename,
            saved_filename=saved_filename,
            file_path=str(file_path),
            file_size=len(file_content),
            image_width=width,
            image_height=height,
            user_id=user_id,
            location=location,
            notes=notes
        )
        db_upload = crud.create_upload(db, upload_data)
        
        # Run YOLO detection and save annotated image
        result_filename = generate_unique_filename(file.filename)
        result_path = settings.RESULTS_DIR / result_filename
        
        yolo_results = yolo_service.detect_and_save(
            str(file_path),
            str(result_path)
        )
        
        detections = yolo_results["detections"]
        processing_time = yolo_results["processing_time_ms"]
        
        # Process each detection
        detection_results = []
        for detection in detections:
            # Map model output name to database disease name
            model_class_name = detection["class_name"]
            disease_name = DISEASE_NAME_MAPPING.get(model_class_name, model_class_name)
            
            # Get or create disease record from database
            db_disease = crud.get_or_create_disease(db, disease_name)
            
            # Calculate severity (special handling for Healthy)
            area_percentage = detection["area_percentage"]
            
            # Healthy leaves don't have severity or affected area
            if disease_name.lower() == "healthy":
                severity = "healthy"
                area_percentage = 0.0  # No affected area for healthy leaves
            else:
                # Calculate severity only for diseased leaves
                severity = severity_service.calculate_severity(area_percentage)
            
            # Create detection record
            detection_data = schemas.DetectionCreate(
                upload_id=db_upload.id,
                disease_id=db_disease.id,
                confidence_score=detection["confidence"],
                affected_area_percentage=area_percentage,
                severity_level=severity,
                bbox_x_min=detection["bbox"]["x1_norm"],
                bbox_y_min=detection["bbox"]["y1_norm"],
                bbox_x_max=detection["bbox"]["x2_norm"],
                bbox_y_max=detection["bbox"]["y2_norm"],
                result_image_path=str(result_path),
                processing_time_ms=processing_time
            )
            db_detection = crud.create_detection(db, detection_data)
            
            # Build response (MVP version - no category or treatment)
            detection_result = schemas.DetectionResult(
                id=db_detection.id,  # Include detection ID for image fetching
                disease_name=db_disease.disease_name,
                confidence=detection["confidence"],
                severity=severity,
                affected_area_percentage=area_percentage,
                bounding_box=schemas.BoundingBox(
                    x_min=detection["bbox"]["x1"],
                    y_min=detection["bbox"]["y1"],
                    x_max=detection["bbox"]["x2"],
                    y_max=detection["bbox"]["y2"],
                    confidence=detection["confidence"]
                )
            )
            detection_results.append(detection_result)
        
        # Build response
        response = schemas.AnalysisResponse(
            upload_id=db_upload.id,
            original_filename=file.filename,
            upload_timestamp=db_upload.upload_timestamp,
            image_width=width,
            image_height=height,
            processing_time_ms=processing_time,
            detections_count=len(detection_results),
            detections=detection_results,
            result_image_url=f"/api/results/{result_filename}",
            status="success",
            message=f"Detected {len(detection_results)} disease(s)" if detection_results else "No diseases detected"
        )
        
        return response
        
    except Exception as e:
        # Clean up uploaded file if error occurs
        if file_path and file_path.exists():
            file_path.unlink()
        
        raise HTTPException(
            status_code=500,
            detail=f"Error processing image: {str(e)}"
        )


@router.get("/model-info")
async def get_model_info():
    """Get information about the loaded YOLO model"""
    try:
        model_info = yolo_service.get_model_info()
        return JSONResponse(content=model_info)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error getting model info: {str(e)}"
        )


@router.get("/severity-info/{level}")
async def get_severity_info(level: str):
    """Get detailed information about a severity level"""
    if level not in ["mild", "moderate", "severe", "healthy"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid severity level. Must be: mild, moderate, severe, or healthy"
        )
    
    info = severity_service.get_severity_info(level)
    return JSONResponse(content=info)


@router.get("/{detection_id}/result-image")
async def get_detection_result_image(
    detection_id: int,
    db: Session = Depends(get_db)
):
    """Get annotated result image for a detection"""
    # Get detection record
    detection = crud.get_detection(db, detection_id)
    
    if not detection:
        raise HTTPException(
            status_code=404,
            detail=f"Detection {detection_id} not found"
        )
    
    # Get result image path
    if not detection.result_image_path:
        raise HTTPException(
            status_code=404,
            detail="Result image not found for this detection"
        )
    
    result_path = Path(detection.result_image_path)
    
    if not result_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Result image file not found on disk"
        )
    
    return FileResponse(
        path=str(result_path),
        media_type="image/jpeg",
        filename=result_path.name
    )


@router.get("/{detection_id}/original-image")
async def get_detection_original_image(
    detection_id: int,
    db: Session = Depends(get_db)
):
    """Get original uploaded image for a detection"""
    # Get detection record
    detection = crud.get_detection(db, detection_id)
    
    if not detection:
        raise HTTPException(
            status_code=404,
            detail=f"Detection {detection_id} not found"
        )
    
    # Get original image path from upload record
    if not detection.upload or not detection.upload.file_path:
        raise HTTPException(
            status_code=404,
            detail="Original image not found for this detection"
        )
    
    upload_path = Path(detection.upload.file_path)
    
    if not upload_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Original image file not found on disk"
        )
    
    return FileResponse(
        path=str(upload_path),
        media_type="image/jpeg",
        filename=upload_path.name
    )
