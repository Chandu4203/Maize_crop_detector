"""
Image processing utilities
"""
import os
import uuid
from pathlib import Path
from typing import Tuple
from PIL import Image
import cv2
import numpy as np
from app.config import settings


def generate_unique_filename(original_filename: str) -> str:
    """
    Generate unique filename while preserving extension
    
    Args:
        original_filename: Original file name
        
    Returns:
        Unique filename with same extension
    """
    extension = Path(original_filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{extension}"
    return unique_name


def save_upload_file(file_content: bytes, filename: str) -> Tuple[str, Path]:
    """
    Save uploaded file to disk
    
    Args:
        file_content: File content as bytes
        filename: Filename to save
        
    Returns:
        Tuple of (relative_path, absolute_path)
    """
    # Create unique filename
    unique_filename = generate_unique_filename(filename)
    
    # Create full path
    file_path = settings.UPLOAD_DIR / unique_filename
    
    # Save file
    with open(file_path, "wb") as f:
        f.write(file_content)
    
    return unique_filename, file_path


def get_image_dimensions(image_path: Path) -> Tuple[int, int]:
    """
    Get image width and height
    
    Args:
        image_path: Path to image
        
    Returns:
        Tuple of (width, height)
    """
    with Image.open(image_path) as img:
        return img.size  # Returns (width, height)


def validate_image_file(filename: str) -> bool:
    """
    Validate if file is an allowed image type
    
    Args:
        filename: Name of file
        
    Returns:
        True if valid image file
    """
    extension = Path(filename).suffix.lower()
    return extension in settings.ALLOWED_EXTENSIONS


def preprocess_image(image_path: Path) -> np.ndarray:
    """
    Preprocess image for YOLO inference
    
    Args:
        image_path: Path to image
        
    Returns:
        Preprocessed image as numpy array
    """
    # Read image
    image = cv2.imread(str(image_path))
    
    if image is None:
        raise ValueError(f"Failed to load image: {image_path}")
    
    # Convert BGR to RGB
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    return image


def create_annotated_image(
    original_path: Path,
    detections: list,
    output_path: Path
) -> Path:
    """
    Create annotated image with bounding boxes
    
    Args:
        original_path: Path to original image
        detections: List of detection dictionaries
        output_path: Path to save annotated image
        
    Returns:
        Path to saved annotated image
    """
    # Read image
    image = cv2.imread(str(original_path))
    
    if image is None:
        raise ValueError(f"Failed to load image: {original_path}")
    
    # Draw bounding boxes for each detection
    for detection in detections:
        bbox = detection.get("bbox", {})
        x1 = int(bbox.get("x1", 0))
        y1 = int(bbox.get("y1", 0))
        x2 = int(bbox.get("x2", 0))
        y2 = int(bbox.get("y2", 0))
        
        confidence = detection.get("confidence", 0)
        class_name = detection.get("class_name", "Unknown")
        
        # Draw rectangle
        color = (0, 255, 0)  # Green
        thickness = 2
        cv2.rectangle(image, (x1, y1), (x2, y2), color, thickness)
        
        # Add label
        label = f"{class_name} {confidence:.2f}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.5
        font_thickness = 1
        
        # Get label size
        (label_width, label_height), _ = cv2.getTextSize(
            label, font, font_scale, font_thickness
        )
        
        # Draw label background
        cv2.rectangle(
            image,
            (x1, y1 - label_height - 5),
            (x1 + label_width, y1),
            color,
            -1
        )
        
        # Draw label text
        cv2.putText(
            image,
            label,
            (x1, y1 - 5),
            font,
            font_scale,
            (0, 0, 0),
            font_thickness
        )
    
    # Save annotated image
    cv2.imwrite(str(output_path), image)
    
    return output_path


def cleanup_old_files(directory: Path, days: int = 7):
    """
    Remove files older than specified days
    
    Args:
        directory: Directory to clean
        days: Number of days to keep files
    """
    import time
    
    current_time = time.time()
    cutoff_time = current_time - (days * 24 * 60 * 60)
    
    for file_path in directory.glob("*"):
        if file_path.is_file():
            file_mtime = file_path.stat().st_mtime
            if file_mtime < cutoff_time:
                try:
                    file_path.unlink()
                    print(f"Deleted old file: {file_path}")
                except Exception as e:
                    print(f"Error deleting {file_path}: {e}")
