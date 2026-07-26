"""
YOLO Model Service for Disease Detection
"""
import time
from pathlib import Path
from typing import List, Dict, Any, Optional
import numpy as np
from ultralytics import YOLO
from app.config import settings


class YOLOService:
    """Service for YOLO model inference"""
    
    def __init__(self):
        """Initialize YOLO model"""
        self.model = None
        self.model_path = settings.MODEL_PATH
        self.confidence_threshold = settings.YOLO_CONFIDENCE_THRESHOLD
        self.iou_threshold = settings.YOLO_IOU_THRESHOLD
        self.load_model()
    
    def load_model(self):
        """Load YOLO model from file"""
        try:
            if not self.model_path.exists():
                raise FileNotFoundError(f"Model file not found at {self.model_path}")
            
            print(f"📦 Loading YOLO model from {self.model_path}")
            self.model = YOLO(str(self.model_path))
            print(f"✅ YOLO model loaded successfully!")
            print(f"   Model classes: {self.model.names}")
            
        except Exception as e:
            print(f"❌ Error loading YOLO model: {e}")
            raise
    
    def detect(self, image_path: str) -> Dict[str, Any]:
        """
        Run YOLO detection on image
        
        Args:
            image_path: Path to image file
            
        Returns:
            Dictionary containing detection results
        """
        if self.model is None:
            raise RuntimeError("YOLO model not loaded")
        
        start_time = time.time()
        
        # Run inference
        results = self.model(
            image_path,
            conf=self.confidence_threshold,
            iou=self.iou_threshold,
            verbose=False
        )
        
        processing_time = int((time.time() - start_time) * 1000)  # Convert to ms
        
        # Parse results
        detections = self._parse_results(results[0])
        
        return {
            "detections": detections,
            "processing_time_ms": processing_time,
            "image_shape": results[0].orig_shape,
            "model_names": self.model.names
        }
    
    def detect_and_save(self, image_path: str, output_path: str) -> Dict[str, Any]:
        """
        Run detection and save annotated image
        
        Args:
            image_path: Path to input image
            output_path: Path to save annotated image
            
        Returns:
            Detection results
        """
        if self.model is None:
            raise RuntimeError("YOLO model not loaded")
        
        start_time = time.time()
        
        # Run inference
        results = self.model(
            image_path,
            conf=self.confidence_threshold,
            iou=self.iou_threshold,
            verbose=False
        )
        
        processing_time = int((time.time() - start_time) * 1000)
        
        # Save annotated image
        annotated_image = results[0].plot()
        import cv2
        cv2.imwrite(output_path, annotated_image)
        
        # Parse results
        detections = self._parse_results(results[0])
        
        return {
            "detections": detections,
            "processing_time_ms": processing_time,
            "image_shape": results[0].orig_shape,
            "model_names": self.model.names,
            "output_path": output_path
        }
    
    def _parse_results(self, result) -> List[Dict[str, Any]]:
        """
        Parse YOLO results into structured format
        
        Args:
            result: YOLO result object
            
        Returns:
            List of detection dictionaries
        """
        detections = []
        
        if result.boxes is None or len(result.boxes) == 0:
            return detections
        
        # Get image dimensions
        img_height, img_width = result.orig_shape
        
        for box in result.boxes:
            # Get bounding box coordinates (xyxy format)
            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
            
            # Normalize coordinates (0-1)
            x1_norm = float(x1 / img_width)
            y1_norm = float(y1 / img_height)
            x2_norm = float(x2 / img_width)
            y2_norm = float(y2 / img_height)
            
            # Get confidence and class
            confidence = float(box.conf[0].cpu().numpy())
            class_id = int(box.cls[0].cpu().numpy())
            class_name = result.names[class_id]
            
            # Calculate box area (percentage of image)
            box_width = x2 - x1
            box_height = y2 - y1
            box_area = box_width * box_height
            image_area = img_width * img_height
            area_percentage = (box_area / image_area) * 100
            
            detection = {
                "class_id": class_id,
                "class_name": class_name,
                "confidence": confidence,
                "bbox": {
                    "x1": float(x1),
                    "y1": float(y1),
                    "x2": float(x2),
                    "y2": float(y2),
                    "x1_norm": x1_norm,
                    "y1_norm": y1_norm,
                    "x2_norm": x2_norm,
                    "y2_norm": y2_norm
                },
                "area_percentage": area_percentage
            }
            
            detections.append(detection)
        
        return detections
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded model"""
        if self.model is None:
            return {"loaded": False}
        
        return {
            "loaded": True,
            "model_path": str(self.model_path),
            "classes": self.model.names,
            "num_classes": len(self.model.names),
            "confidence_threshold": self.confidence_threshold,
            "iou_threshold": self.iou_threshold
        }


# Create singleton instance
yolo_service = YOLOService()
