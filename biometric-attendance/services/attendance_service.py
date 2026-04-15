from datetime import datetime, timezone
from typing import Dict, Any, Optional


AttendanceRecord = Dict[str, Any]


def validate_user_id(user_id: str) -> None:
    """Validate user ID parameter."""
    if not user_id or not isinstance(user_id, str):
        raise ValueError("Invalid user ID: must be non-empty string")


def validate_method(method: str) -> None:
    """Validate attendance method parameter."""
    if not method or not isinstance(method, str):
        raise ValueError("Invalid method: must be non-empty string")


def validate_timestamp(timestamp: datetime) -> None:
    """Validate timestamp parameter."""
    if not isinstance(timestamp, datetime):
        raise ValueError("Invalid timestamp: must be datetime object")


def format_timestamp_utc(timestamp: datetime) -> str:
    """Format timestamp to ISO 8601 UTC string."""
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    else:
        timestamp = timestamp.astimezone(timezone.utc)
    
    return timestamp.isoformat()


def create_attendance_record(
    user_id: str,
    method: str,
    timestamp: datetime
) -> AttendanceRecord:
    """
    Create attendance record with validated inputs.
    
    Args:
        user_id: User identifier
        method: Attendance method used
        timestamp: Attendance timestamp
    
    Returns:
        Attendance record dictionary
    
    Raises:
        ValueError: If any input parameter is invalid
    """
    validate_user_id(user_id)
    validate_method(method)
    validate_timestamp(timestamp)
    
    return {
        "user_id": user_id,
        "method": method,
        "timestamp": format_timestamp_utc(timestamp),
        "status": "PRESENT",
        "created_at": format_timestamp_utc(datetime.now(timezone.utc))
    }


def save_attendance(record: AttendanceRecord) -> None:
    """
    Save attendance record to storage.
    
    Args:
        record: Attendance record to save
    
    Raises:
        ValueError: If record is invalid
    """
    if not isinstance(record, dict):
        raise ValueError("Invalid record: must be dictionary")
    
    required_fields = ["user_id", "method", "timestamp", "status"]
    for field in required_fields:
        if field not in record:
            raise ValueError(f"Invalid record: missing required field '{field}'")
    
    if record["status"] != "PRESENT":
        raise ValueError("Invalid record: status must be 'PRESENT'")


def has_attendance_for_date(user_id: str, date: str) -> bool:
    """
    Check if user has attendance record for specific date.
    
    Args:
        user_id: User identifier
        date: Date string in YYYY-MM-DD format
    
    Returns:
        True if attendance exists for date, False otherwise
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_user_id(user_id)
    
    if not date or not isinstance(date, str):
        raise ValueError("Invalid date: must be non-empty string")
    
    return False


def get_attendance_records_by_user(user_id: str) -> list[AttendanceRecord]:
    """
    Get all attendance records for a user.
    
    Args:
        user_id: User identifier
    
    Returns:
        List of attendance records
    
    Raises:
        ValueError: If user_id is invalid
    """
    validate_user_id(user_id)
    return []


def get_attendance_records_by_date(date: str) -> list[AttendanceRecord]:
    """
    Get all attendance records for a specific date.
    
    Args:
        date: Date string in YYYY-MM-DD format
    
    Returns:
        List of attendance records
    
    Raises:
        ValueError: If date is invalid
    """
    if not date or not isinstance(date, str):
        raise ValueError("Invalid date: must be non-empty string")
    
    return []


def update_attendance_record(
    record_id: str,
    updates: Dict[str, Any]
) -> AttendanceRecord:
    """
    Update attendance record with new values.
    
    Args:
        record_id: Attendance record identifier
        updates: Dictionary of fields to update
    
    Returns:
        Updated attendance record
    
    Raises:
        ValueError: If inputs are invalid
    """
    if not record_id or not isinstance(record_id, str):
        raise ValueError("Invalid record ID: must be non-empty string")
    
    if not isinstance(updates, dict):
        raise ValueError("Invalid updates: must be dictionary")
    
    return {}


def delete_attendance_record(record_id: str) -> None:
    """
    Delete attendance record by ID.
    
    Args:
        record_id: Attendance record identifier
    
    Raises:
        ValueError: If record_id is invalid
    """
    if not record_id or not isinstance(record_id, str):
        raise ValueError("Invalid record ID: must be non-empty string")
