"""
CRUD (Create, Read, Update, Delete) operations for database
"""
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from app import models, schemas


# ==================== Upload CRUD ====================

def create_upload(db: Session, upload: schemas.UploadCreate) -> models.Upload:
    """Create new upload record"""
    db_upload = models.Upload(**upload.model_dump())
    db.add(db_upload)
    db.commit()
    db.refresh(db_upload)
    return db_upload


def get_upload(db: Session, upload_id: int) -> Optional[models.Upload]:
    """Get upload by ID"""
    return db.query(models.Upload).filter(models.Upload.id == upload_id).first()


def get_uploads(db: Session, skip: int = 0, limit: int = 100) -> List[models.Upload]:
    """Get list of uploads with pagination"""
    return db.query(models.Upload).offset(skip).limit(limit).all()


# ==================== Disease CRUD ====================

def get_or_create_disease(
    db: Session,
    disease_name: str
) -> models.Disease:
    """Get existing disease or create new one if doesn't exist"""
    # Try to get existing disease
    db_disease = db.query(models.Disease).filter(
        models.Disease.disease_name == disease_name
    ).first()
    
    # If doesn't exist, create it
    if db_disease is None:
        db_disease = models.Disease(disease_name=disease_name)
        db.add(db_disease)
        db.commit()
        db.refresh(db_disease)
    
    return db_disease


def create_disease(
    db: Session,
    disease_name: str
) -> models.Disease:
    """Create disease record (MVP version)"""
    db_disease = models.Disease(
        disease_name=disease_name
    )
    db.add(db_disease)
    db.commit()
    db.refresh(db_disease)
    return db_disease


def get_disease_by_name(db: Session, disease_name: str) -> Optional[models.Disease]:
    """Get disease by name"""
    return db.query(models.Disease).filter(
        models.Disease.disease_name == disease_name
    ).first()


def get_disease_by_id(db: Session, disease_id: int) -> Optional[models.Disease]:
    """Get disease by ID"""
    return db.query(models.Disease).filter(models.Disease.id == disease_id).first()


def get_all_diseases(db: Session) -> List[models.Disease]:
    """Get all diseases (MVP version)"""
    return db.query(models.Disease).all()


# ==================== Detection CRUD ====================

def create_detection(db: Session, detection: schemas.DetectionCreate) -> models.Detection:
    """Create detection record"""
    db_detection = models.Detection(**detection.model_dump())
    db.add(db_detection)
    db.commit()
    db.refresh(db_detection)
    return db_detection


def get_detection(db: Session, detection_id: int) -> Optional[models.Detection]:
    """Get detection by ID with related data (MVP version)"""
    return db.query(models.Detection).options(
        joinedload(models.Detection.disease),
        joinedload(models.Detection.upload)
    ).filter(models.Detection.id == detection_id).first()


def get_detections_by_upload(db: Session, upload_id: int) -> List[models.Detection]:
    """Get all detections for an upload (MVP version)"""
    return db.query(models.Detection).options(
        joinedload(models.Detection.disease)
    ).filter(models.Detection.upload_id == upload_id).all()


def get_all_detections(
    db: Session, 
    skip: int = 0, 
    limit: int = 100
) -> List[models.Detection]:
    """Get all detections with pagination (MVP version)"""
    return db.query(models.Detection).options(
        joinedload(models.Detection.disease),
        joinedload(models.Detection.upload)
    ).offset(skip).limit(limit).all()


def get_detections_count(db: Session) -> int:
    """Get total count of detections"""
    return db.query(models.Detection).count()


# ==================== Statistics ====================

def get_disease_statistics(db: Session):
    """Get statistics about detected diseases"""
    from sqlalchemy import func
    
    results = db.query(
        models.Disease.disease_name,
        func.count(models.Detection.id).label('count'),
        func.avg(models.Detection.confidence_score).label('avg_confidence'),
        func.avg(models.Detection.affected_area_percentage).label('avg_affected_area')
    ).join(models.Detection).group_by(models.Disease.disease_name).all()
    
    return results


def get_severity_statistics(db: Session):
    """Get statistics about severity levels"""
    from sqlalchemy import func
    
    results = db.query(
        models.Detection.severity_level,
        func.count(models.Detection.id).label('count')
    ).group_by(models.Detection.severity_level).all()
    
    return results
