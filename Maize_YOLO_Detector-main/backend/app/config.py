"""
Configuration settings for the application
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional
from urllib.parse import quote_plus


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    APP_NAME: str = "Maize Leaf Disease Detection API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "Asai2005@"
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 2005
    DB_NAME: str = "maize_detection"
    
    @property
    def DATABASE_URL(self) -> str:
        """Construct database URL with proper encoding"""
        # URL encode the password to handle special characters like @
        encoded_password = quote_plus(self.DB_PASSWORD)
        return f"postgresql://{self.DB_USER}:{encoded_password}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    # Paths
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    RESULTS_DIR: Path = BASE_DIR / "results"
    MODEL_PATH: Path = BASE_DIR / "model" / "best.pt"
    
    # File Upload
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {".jpg", ".jpeg", ".png", ".bmp"}
    
    # YOLO Model
    YOLO_CONFIDENCE_THRESHOLD: float = 0.25
    YOLO_IOU_THRESHOLD: float = 0.45
    
    # Severity Thresholds (percentage of leaf area affected)
    SEVERITY_MILD: float = 10.0      # < 10% affected = mild
    SEVERITY_MODERATE: float = 30.0  # 10-30% = moderate
                                      # > 30% = severe
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Ensure directories exist
settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
settings.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
