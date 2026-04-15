from datetime import datetime, timezone
from typing import Dict, Any
from core.decision_engine import BiometricResult
from controllers.attendance_controller import process_attendance


def validate_user_id(user_id: str) -> bool:
    """Validate user ID format and existence."""
    if not user_id or not isinstance(user_id, str):
        return False
    return len(user_id.strip()) > 0


def validate_biometric_method(method: str) -> bool:
    """Validate biometric method is supported."""
    supported_methods = {"FINGERPRINT", "FACE"}
    return method in supported_methods


def validate_verification_score(score: float) -> bool:
    """Validate verification score is within valid range."""
    return isinstance(score, (int, float)) and 0.0 <= score <= 1.0


def create_biometric_result(
    method: str,
    verification_score: float,
    device_trust: bool,
    timestamp: datetime
) -> BiometricResult:
    """Create BiometricResult object from verification inputs."""
    return BiometricResult(
        biometric_type=method,
        confidence_score=verification_score,
        device_trust=device_trust,
        timestamp=timestamp,
        processing_time=0.0,
        device_id="",
        location=""
    )


def create_error_response(message: str) -> Dict[str, Any]:
    """Create standardized error response."""
    return {
        "success": False,
        "message": message,
        "attendance_data": None
    }


def verify_and_process_biometric(
    user_id: str,
    method: str,
    verification_score: float,
    device_trust: bool
) -> Dict[str, Any]:
    """
    Verify biometric inputs and process attendance request.
    
    Args:
        user_id: User identifier
        method: Biometric method ("FINGERPRINT" or "FACE")
        verification_score: Confidence score from biometric SDK (0.0-1.0)
        device_trust: Whether device passed integrity checks
    
    Returns:
        Dictionary containing attendance processing result
    """
    if not validate_user_id(user_id):
        return create_error_response("Invalid user ID")
    
    if not validate_biometric_method(method):
        return create_error_response(f"Unsupported biometric method: {method}")
    
    if not validate_verification_score(verification_score):
        return create_error_response("Invalid verification score: must be between 0.0 and 1.0")
    
    timestamp = datetime.now(timezone.utc)
    biometric_result = create_biometric_result(
        method, verification_score, device_trust, timestamp
    )
    
    return process_attendance(user_id, biometric_result)