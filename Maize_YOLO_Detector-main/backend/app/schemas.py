"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, List


# ==================== Upload Schemas ====================

class UploadBase(BaseModel):
    """Base schema for upload"""
    original_filename: str
    user_id: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None


class UploadCreate(UploadBase):
    """Schema for creating upload"""
    saved_filename: str
    file_path: str
    file_size: int
    image_width: int
    image_height: int


class UploadResponse(UploadBase):
    """Schema for upload response"""
    id: int
    saved_filename: str
    file_path: str
    file_size: int
    image_width: int
    image_height: int
    upload_timestamp: datetime
    
    class Config:
        from_attributes = True


# ==================== Disease Schemas ====================

class DiseaseBase(BaseModel):
    """Base schema for disease (minimal MVP version)"""
    disease_name: str


class DiseaseResponse(DiseaseBase):
    """Schema for disease response"""
    id: int
    
    class Config:
        from_attributes = True


# ==================== Detection Schemas ====================

class DetectionBase(BaseModel):
    """Base schema for detection"""
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    affected_area_percentage: float = Field(..., ge=0.0, le=100.0)
    severity_level: str
    
    @validator('severity_level')
    def validate_severity(cls, v):
        if v not in ['mild', 'moderate', 'severe', 'healthy', 'N/A']:
            raise ValueError('Severity must be mild, moderate, severe, healthy, or N/A')
        return v


class DetectionCreate(DetectionBase):
    """Schema for creating detection"""
    upload_id: int
    disease_id: int
    bbox_x_min: Optional[float] = None
    bbox_y_min: Optional[float] = None
    bbox_x_max: Optional[float] = None
    bbox_y_max: Optional[float] = None
    result_image_path: Optional[str] = None
    processing_time_ms: Optional[int] = None


class DetectionResponse(DetectionBase):
    """Schema for detection response"""
    id: int
    upload_id: int
    disease: DiseaseResponse
    bbox_x_min: Optional[float]
    bbox_y_min: Optional[float]
    bbox_x_max: Optional[float]
    bbox_y_max: Optional[float]
    result_image_path: Optional[str]
    detection_timestamp: datetime
    processing_time_ms: Optional[int]
    
    class Config:
        from_attributes = True


class DetectionFullResponse(DetectionResponse):
    """Full detection response including upload info"""
    upload: UploadResponse
    
    class Config:
        from_attributes = True


# ==================== Analysis Schemas ====================

class AnalysisRequest(BaseModel):
    """Request schema for disease analysis"""
    user_id: Optional[str] = None
    location: Optional[str] = None
    notes: Optional[str] = None


class BoundingBox(BaseModel):
    """Bounding box coordinates"""
    x_min: float
    y_min: float
    x_max: float
    y_max: float
    confidence: float


class DetectionResult(BaseModel):
    """Single detection result (MVP version)"""
    id: Optional[int] = None  # Detection ID for fetching images
    disease_name: str
    confidence: float
    severity: str
    affected_area_percentage: float
    bounding_box: BoundingBox


class AnalysisResponse(BaseModel):
    """Response schema for disease analysis"""
    upload_id: int
    original_filename: str
    upload_timestamp: datetime
    image_width: int
    image_height: int
    processing_time_ms: int
    detections_count: int
    detections: List[DetectionResult]
    result_image_url: Optional[str] = None
    status: str = "success"
    message: str = "Disease detection completed successfully"


class HistoryResponse(BaseModel):
    """Response schema for detection history"""
    total_count: int
    page: int
    page_size: int
    results: List[DetectionFullResponse]


# ==================== Error Schemas ====================

class ErrorResponse(BaseModel):
    """Standard error response"""
    status: str = "error"
    message: str
    detail: Optional[str] = None


# ==================== Health Check ====================

class HealthCheckResponse(BaseModel):
    """Health check response"""
    model_config = {"protected_namespaces": ()}
    
    status: str
    app_name: str
    version: str
    database: str
    model_loaded: bool
