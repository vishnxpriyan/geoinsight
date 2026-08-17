class GeoInsightException(Exception):
    """Base exception for all GeoInsight AI errors."""
    def __init__(self, message: str, status_code: int = 400, details: dict = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.details = details or {}

class LocationError(GeoInsightException):
    """Raised when geocoding or boundary resolution fails."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=404, details=details)

class NetworkError(GeoInsightException):
    """Raised when OSM or network connectivity fails."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=502, details=details)

class DataError(GeoInsightException):
    """Raised when uploaded datasets or tabular records are invalid."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=422, details=details)

class AnalysisError(GeoInsightException):
    """Raised when spatial/accessibility/shadow computation encounters an error."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=400, details=details)

class MLError(GeoInsightException):
    """Raised when machine learning training or inference fails."""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, status_code=400, details=details)
