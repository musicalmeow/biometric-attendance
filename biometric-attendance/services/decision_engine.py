from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class BiometricResult:
    """Biometric verification result data model."""
    method: str
    confidence_score: float
    device_trust: bool
    timestamp: datetime
    processing_time: float = 0.0
    device_id: str = ""
    location: str = ""


@dataclass
class DecisionResult:
    """Decision engine result data model."""
    approved: bool
    reason: str
    method_used: Optional[str]


def validate_confidence_score(score: float) -> bool:
    """Validate confidence score is within valid range."""
    return isinstance(score, (int, float)) and 0.0 <= score <= 1.0


def get_minimum_confidence_threshold(method: str) -> float:
    """Get minimum confidence threshold for biometric method."""
    thresholds = {
        "FACE": 0.75,
        "FINGERPRINT": 0.85
    }
    return thresholds.get(method, 0.0)


def is_supported_method(method: str) -> bool:
    """Check if biometric method is supported."""
    supported_methods = {"FACE", "FINGERPRINT"}
    return method in supported_methods


def create_approval_result(method: str) -> DecisionResult:
    """Create approval decision result."""
    return DecisionResult(
        approved=True,
        reason="Biometric verification successful",
        method_used=method
    )


def create_rejection_result(reason: str) -> DecisionResult:
    """Create rejection decision result."""
    return DecisionResult(
        approved=False,
        reason=reason,
        method_used=None
    )


def evaluate_attendance(biometric_result: BiometricResult) -> DecisionResult:
    """
    Evaluate attendance request based on biometric verification result.
    
    Args:
        biometric_result: Biometric verification result to evaluate
    
    Returns:
        Decision result with approval status and reason
    """
    if not biometric_result.device_trust:
        return create_rejection_result("Device trust verification failed")
    
    if not is_supported_method(biometric_result.method):
        return create_rejection_result(f"Unsupported biometric method: {biometric_result.method}")
    
    if not validate_confidence_score(biometric_result.confidence_score):
        return create_rejection_result("Invalid confidence score: must be between 0.0 and 1.0")
    
    minimum_threshold = get_minimum_confidence_threshold(biometric_result.method)
    
    if biometric_result.confidence_score < minimum_threshold:
        return create_rejection_result(
            f"Confidence score {biometric_result.confidence_score:.2f} below minimum threshold {minimum_threshold:.2f}"
        )
    
    return create_approval_result(biometric_result.method)
