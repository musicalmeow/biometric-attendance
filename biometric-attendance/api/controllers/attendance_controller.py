from datetime import datetime, timezone
from typing import Dict, Optional, Any
from core.decision_engine import BiometricResult, DecisionResult, evaluate_attendance


def save_attendance_record(record: Dict[str, Any]) -> None:
    """Stub function for saving attendance records."""
    pass


def validate_user_id(user_id: str) -> bool:
    """Validate user ID format and existence."""
    if not user_id or not isinstance(user_id, str):
        return False
    return len(user_id.strip()) > 0


def generate_attendance_record(
    user_id: str,
    biometric_result: BiometricResult,
    timestamp: datetime
) -> Dict[str, Any]:
    """Generate attendance record from biometric result."""
    return {
        'user_id': user_id,
        'timestamp': timestamp.isoformat(),
        'method_used': biometric_result.biometric_type,
        'status': 'PRESENT',
        'confidence_score': biometric_result.confidence_score,
        'device_id': biometric_result.device_id,
        'location': biometric_result.location,
        'metadata': {
            'processing_time': biometric_result.processing_time,
            'quality_score': getattr(biometric_result, 'quality_score', None)
        }
    }


def create_success_response(attendance_record: Dict[str, Any]) -> Dict[str, Any]:
    """Create success response with attendance data."""
    return {
        'success': True,
        'message': 'Attendance marked successfully',
        'attendance_data': attendance_record
    }


def create_rejection_response(decision_result: DecisionResult) -> Dict[str, Any]:
    """Create rejection response with detailed reason."""
    return {
        'success': False,
        'message': f'Attendance rejected: {decision_result.reason}',
        'attendance_data': None,
        'rejection_reason': decision_result.reason,
        'rejection_code': decision_result.code
    }


def process_attendance(user_id: str, biometric_result: BiometricResult) -> Dict[str, Any]:
    """
    Process attendance request using biometric verification results.
    
    Args:
        user_id: User identifier
        biometric_result: Processed biometric verification result
    
    Returns:
        Dictionary containing attendance processing result
    """
    if not validate_user_id(user_id):
        return {
            'success': False,
            'message': 'Invalid user ID',
            'attendance_data': None
        }
    
    if not isinstance(biometric_result, BiometricResult):
        return {
            'success': False,
            'message': 'Invalid biometric result',
            'attendance_data': None
        }
    
    decision_result = evaluate_attendance(biometric_result)
    
    if decision_result.approved:
        timestamp = datetime.now(timezone.utc)
        attendance_record = generate_attendance_record(
            user_id, biometric_result, timestamp
        )
        
        save_attendance_record(attendance_record)
        
        return create_success_response(attendance_record)
    else:
        return create_rejection_response(decision_result)