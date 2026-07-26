# Routes package
from .detection import router as detection_router
from .history import router as history_router

__all__ = ["detection_router", "history_router"]
