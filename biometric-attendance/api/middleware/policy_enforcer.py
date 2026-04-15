from functools import wraps
from datetime import datetime, timezone
from flask import request, jsonify
from typing import Callable, Any


def has_already_marked(user_id: str, date: str) -> bool:
    """Stub function to check if attendance already marked."""
    return False


def is_within_attendance_window(current_time: datetime) -> bool:
    """Stub function to check if current time is within attendance window."""
    return True


def create_error_response(message: str, status_code: int) -> tuple:
    """Create standardized error response."""
    response = {
        "success": False,
        "message": message
    }
    return jsonify(response), status_code


def get_current_utc_date() -> str:
    """Get current UTC date as string."""
    return datetime.now(timezone.utc).strftime('%Y-%m-%d')


def get_current_utc_time() -> datetime:
    """Get current UTC datetime."""
    return datetime.now(timezone.utc)


def get_user_from_context() -> str:
    """Extract user ID from request context."""
    if not hasattr(request, 'context'):
        raise ValueError("User context not found")
    
    user_id = request.context.get('user_id')
    if not user_id:
        raise ValueError("User ID not found in context")
    
    return user_id


def enforce_attendance_policy(f: Callable) -> Callable:
    """
    Attendance policy enforcement middleware decorator.
    
    Enforces time-based attendance rules and prevents duplicate marking.
    
    Args:
        f: Function to be decorated
    
    Returns:
        Decorated function with policy enforcement
    """
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        try:
            user_id = get_user_from_context()
        except ValueError as e:
            return create_error_response(str(e), 401)
        
        current_date = get_current_utc_date()
        current_time = get_current_utc_time()
        
        if has_already_marked(user_id, current_date):
            return create_error_response(
                "Attendance already marked for today", 409
            )
        
        if not is_within_attendance_window(current_time):
            return create_error_response(
                "Outside allowed attendance window", 403
            )
        
        return f(*args, **kwargs)
    
    return decorated_function


def check_attendance_eligibility(user_id: str) -> dict:
    """
    Check if user is eligible to mark attendance.
    
    Args:
        user_id: User identifier
    
    Returns:
        Dictionary containing eligibility status and reason
    """
    current_date = get_current_utc_date()
    current_time = get_current_utc_time()
    
    if has_already_marked(user_id, current_date):
        return {
            "eligible": False,
            "reason": "Attendance already marked for today"
        }
    
    if not is_within_attendance_window(current_time):
        return {
            "eligible": False,
            "reason": "Outside allowed attendance window"
        }
    
    return {
        "eligible": True,
        "reason": "Eligible to mark attendance"
    }


def get_attendance_window_status() -> dict:
    """
    Get current attendance window status.
    
    Returns:
        Dictionary containing window status information
    """
    current_time = get_current_utc_time()
    within_window = is_within_attendance_window(current_time)
    
    return {
        "current_time": current_time.isoformat(),
        "within_window": within_window,
        "window_status": "OPEN" if within_window else "CLOSED"
    }
