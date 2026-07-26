"""
Severity Analysis Service
"""
from app.config import settings
from typing import Dict, Any


class SeverityService:
    """Service for calculating disease severity"""
    
    def __init__(self):
        """Initialize severity thresholds"""
        self.mild_threshold = settings.SEVERITY_MILD
        self.moderate_threshold = settings.SEVERITY_MODERATE
    
    def calculate_severity(self, affected_area_percentage: float) -> str:
        """
        Calculate severity level based on affected area percentage
        
        Args:
            affected_area_percentage: Percentage of leaf area affected (0-100)
            
        Returns:
            Severity level: 'mild', 'moderate', or 'severe'
        """
        if affected_area_percentage < self.mild_threshold:
            return "mild"
        elif affected_area_percentage < self.moderate_threshold:
            return "moderate"
        else:
            return "severe"
    
    def get_severity_info(self, severity_level: str) -> Dict[str, Any]:
        """
        Get detailed information about severity level
        
        Args:
            severity_level: Severity level ('mild', 'moderate', 'severe', or 'healthy')
            
        Returns:
            Dictionary with severity information
        """
        severity_info = {
            "healthy": {
                "level": "healthy",
                "description": "No disease detected - leaf is healthy",
                "color": "#00C853",  # Green
                "action": "No treatment needed. Continue regular monitoring.",
                "urgency": "none"
            },
            "mild": {
                "level": "mild",
                "description": "Early stage infection with minimal leaf damage",
                "color": "#FFA500",  # Orange
                "action": "Monitor closely and consider preventive treatment",
                "urgency": "low"
            },
            "moderate": {
                "level": "moderate",
                "description": "Significant infection requiring treatment",
                "color": "#FF8C00",  # Dark Orange
                "action": "Apply recommended fungicide or treatment immediately",
                "urgency": "medium"
            },
            "severe": {
                "level": "severe",
                "description": "Advanced infection with extensive leaf damage",
                "color": "#FF0000",  # Red
                "action": "Urgent intervention required; consider removing severely affected plants",
                "urgency": "high"
            }
        }
        
        return severity_info.get(severity_level, severity_info["mild"])
    
    def analyze_multiple_detections(self, detections: list) -> Dict[str, Any]:
        """
        Analyze severity across multiple detections
        
        Args:
            detections: List of detection dictionaries with area_percentage
            
        Returns:
            Overall severity analysis
        """
        if not detections:
            return {
                "overall_severity": "none",
                "total_affected_area": 0.0,
                "max_affected_area": 0.0,
                "detection_count": 0
            }
        
        # Calculate statistics
        area_percentages = [d.get("area_percentage", 0) for d in detections]
        total_affected = sum(area_percentages)
        max_affected = max(area_percentages)
        avg_affected = total_affected / len(detections)
        
        # Determine overall severity based on maximum affected area
        overall_severity = self.calculate_severity(max_affected)
        
        return {
            "overall_severity": overall_severity,
            "total_affected_area": round(total_affected, 2),
            "max_affected_area": round(max_affected, 2),
            "avg_affected_area": round(avg_affected, 2),
            "detection_count": len(detections),
            "severity_info": self.get_severity_info(overall_severity)
        }


# Create singleton instance
severity_service = SeverityService()
