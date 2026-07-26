"""
History and Results API Routes
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import Optional
from pathlib import Path

from app.database import get_db
from app import crud, schemas
from app.config import settings

router = APIRouter(prefix="/api", tags=["History"])


@router.get("/history", response_model=schemas.HistoryResponse)
async def get_detection_history(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of records to return"),
    db: Session = Depends(get_db)
):
    """
    Get detection history with pagination
    
    Returns list of all previous disease detections
    """
    try:
        # Get detections
        detections = crud.get_all_detections(db, skip=skip, limit=limit)
        total_count = crud.get_detections_count(db)
        
        # Convert to response format (MVP version)
        results = []
        for detection in detections:
            result = schemas.DetectionFullResponse(
                id=detection.id,
                upload_id=detection.upload_id,
                confidence_score=detection.confidence_score,
                affected_area_percentage=detection.affected_area_percentage,
                severity_level=detection.severity_level,
                bbox_x_min=detection.bbox_x_min,
                bbox_y_min=detection.bbox_y_min,
                bbox_x_max=detection.bbox_x_max,
                bbox_y_max=detection.bbox_y_max,
                result_image_path=detection.result_image_path,
                detection_timestamp=detection.detection_timestamp,
                processing_time_ms=detection.processing_time_ms,
                disease=schemas.DiseaseResponse(
                    id=detection.disease.id,
                    disease_name=detection.disease.disease_name
                ),
                upload=schemas.UploadResponse(
                    id=detection.upload.id,
                    original_filename=detection.upload.original_filename,
                    saved_filename=detection.upload.saved_filename,
                    file_path=detection.upload.file_path,
                    file_size=detection.upload.file_size,
                    image_width=detection.upload.image_width,
                    image_height=detection.upload.image_height,
                    upload_timestamp=detection.upload.upload_timestamp,
                    user_id=detection.upload.user_id,
                    location=detection.upload.location,
                    notes=detection.upload.notes
                )
            )
            results.append(result)
        
        page = (skip // limit) + 1 if limit > 0 else 1
        
        return schemas.HistoryResponse(
            total_count=total_count,
            page=page,
            page_size=limit,
            results=results
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching history: {str(e)}"
        )


@router.get("/detection/{detection_id}")
async def get_detection_by_id(
    detection_id: int,
    db: Session = Depends(get_db)
):
    """Get specific detection by ID"""
    detection = crud.get_detection(db, detection_id)
    
    if not detection:
        raise HTTPException(
            status_code=404,
            detail=f"Detection {detection_id} not found"
        )
    
    return detection


@router.get("/upload/{upload_id}")
async def get_upload_detections(
    upload_id: int,
    db: Session = Depends(get_db)
):
    """Get all detections for a specific upload"""
    upload = crud.get_upload(db, upload_id)
    
    if not upload:
        raise HTTPException(
            status_code=404,
            detail=f"Upload {upload_id} not found"
        )
    
    detections = crud.get_detections_by_upload(db, upload_id)
    
    return {
        "upload": upload,
        "detections": detections,
        "count": len(detections)
    }


@router.get("/results/{filename}")
async def get_result_image(filename: str):
    """
    Download annotated result image
    
    Returns the image file with disease detection annotations
    """
    file_path = settings.RESULTS_DIR / filename
    
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Result image not found: {filename}"
        )
    
    return FileResponse(
        path=str(file_path),
        media_type="image/jpeg",
        filename=filename
    )


@router.get("/uploads/{filename}")
async def get_upload_image(filename: str):
    """
    Download original uploaded image
    """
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


@router.get("/statistics/diseases")
async def get_disease_statistics(db: Session = Depends(get_db)):
    """Get statistics about detected diseases"""
    try:
        stats = crud.get_disease_statistics(db)
        
        results = []
        for disease_name, count, avg_confidence, avg_affected in stats:
            results.append({
                "disease_name": disease_name,
                "detection_count": count,
                "avg_confidence": round(float(avg_confidence), 3),
                "avg_affected_area": round(float(avg_affected), 2)
            })
        
        return {
            "total_diseases": len(results),
            "statistics": results
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching statistics: {str(e)}"
        )


@router.get("/statistics/severity")
async def get_severity_statistics(db: Session = Depends(get_db)):
    """Get statistics about severity levels"""
    try:
        stats = crud.get_severity_statistics(db)
        
        results = {}
        total = 0
        for severity_level, count in stats:
            results[severity_level] = count
            total += count
        
        # Calculate percentages
        percentages = {}
        for level, count in results.items():
            percentages[level] = round((count / total * 100), 2) if total > 0 else 0
        
        return {
            "total_detections": total,
            "counts": results,
            "percentages": percentages
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching statistics: {str(e)}"
        )


@router.get("/diseases")
async def list_all_diseases(db: Session = Depends(get_db)):
    """List all diseases in database"""
    try:
        diseases = crud.get_all_diseases(db)
        return {
            "total": len(diseases),
            "diseases": diseases
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching diseases: {str(e)}"
        )


# Removed /categories endpoint - not part of MVP schema
