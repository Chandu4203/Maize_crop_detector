"""
SQLAlchemy Database Models
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Upload(Base):
    """Stores information about uploaded images"""
    __tablename__ = "uploads"
    
    id = Column(Integer, primary_key=True, index=True)
    original_filename = Column(String(255), nullable=False)
    saved_filename = Column(String(255), unique=True, nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer)  # in bytes
    image_width = Column(Integer)
    image_height = Column(Integer)
    upload_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    user_id = Column(String(100), nullable=True)  # Optional user tracking
    location = Column(String(200), nullable=True)  # Optional farm location
    notes = Column(Text, nullable=True)  # User notes
    
    # Relationship
    detections = relationship("Detection", back_populates="upload", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Upload(id={self.id}, filename={self.original_filename})>"


class Disease(Base):
    """Master list of diseases (minimal MVP version)"""
    __tablename__ = "diseases"
    
    id = Column(Integer, primary_key=True, index=True)
    disease_name = Column(String(200), unique=True, nullable=False, index=True)
    
    # Relationship
    detections = relationship("Detection", back_populates="disease")
    
    def __repr__(self):
        return f"<Disease(id={self.id}, name={self.disease_name})>"


class Detection(Base):
    """Stores detection results for each uploaded image"""
    __tablename__ = "detections"
    
    id = Column(Integer, primary_key=True, index=True)
    upload_id = Column(Integer, ForeignKey("uploads.id"), nullable=False)
    disease_id = Column(Integer, ForeignKey("diseases.id"), nullable=False)
    
    # Detection results
    confidence_score = Column(Float, nullable=False)  # YOLO confidence (0-1)
    affected_area_percentage = Column(Float, nullable=False)  # % of leaf affected
    severity_level = Column(String(20), nullable=False)  # mild, moderate, severe
    
    # Bounding box coordinates (normalized 0-1)
    bbox_x_min = Column(Float)
    bbox_y_min = Column(Float)
    bbox_x_max = Column(Float)
    bbox_y_max = Column(Float)
    
    # Result image with annotations
    result_image_path = Column(String(500), nullable=True)
    
    # Metadata
    detection_timestamp = Column(DateTime(timezone=True), server_default=func.now())
    processing_time_ms = Column(Integer, nullable=True)  # How long detection took
    
    # Relationships
    upload = relationship("Upload", back_populates="detections")
    disease = relationship("Disease", back_populates="detections")
    
    def __repr__(self):
        return f"<Detection(id={self.id}, disease={self.disease_id}, severity={self.severity_level})>"


class SystemMetrics(Base):
    """Track system performance and usage"""
    __tablename__ = "system_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    total_uploads = Column(Integer, default=0)
    total_detections = Column(Integer, default=0)
    avg_processing_time_ms = Column(Float, nullable=True)
    avg_confidence_score = Column(Float, nullable=True)
    
    def __repr__(self):
        return f"<SystemMetrics(id={self.id}, uploads={self.total_uploads})>"
