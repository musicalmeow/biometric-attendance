from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from collections import defaultdict, Counter


AttendanceRecord = Dict[str, Any]


def validate_date_string(date_str: str) -> None:
    """Validate date string format."""
    if not date_str or not isinstance(date_str, str):
        raise ValueError("Invalid date: must be non-empty string")
    
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        raise ValueError("Invalid date format: must be YYYY-MM-DD")


def validate_user_id(user_id: str) -> None:
    """Validate user ID parameter."""
    if not user_id or not isinstance(user_id, str):
        raise ValueError("Invalid user ID: must be non-empty string")


def validate_attendance_records(records: List[AttendanceRecord]) -> None:
    """Validate attendance records list."""
    if not isinstance(records, list):
        raise ValueError("Invalid records: must be a list")
    
    for i, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"Invalid record at index {i}: must be a dictionary")
        
        required_fields = ['user_id', 'method', 'timestamp', 'status']
        for field in required_fields:
            if field not in record:
                raise ValueError(f"Invalid record at index {i}: missing required field '{field}'")


def extract_date_from_timestamp(timestamp_str: str) -> str:
    """Extract date from ISO timestamp string."""
    try:
        dt = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        return dt.strftime('%Y-%m-%d')
    except (ValueError, AttributeError):
        raise ValueError(f"Invalid timestamp format: {timestamp_str}")


def filter_records_by_date(records: List[AttendanceRecord], date: str) -> List[AttendanceRecord]:
    """Filter attendance records by specific date."""
    return [
        record for record in records
        if extract_date_from_timestamp(record['timestamp']) == date
    ]


def filter_records_by_user(records: List[AttendanceRecord], user_id: str) -> List[AttendanceRecord]:
    """Filter attendance records by user ID."""
    return [
        record for record in records
        if record['user_id'] == user_id
    ]


def generate_daily_report(
    records: List[AttendanceRecord],
    date: str
) -> Dict[str, Any]:
    """
    Generate daily attendance report for specified date.
    
    Args:
        records: List of attendance records
        date: Date string in YYYY-MM-DD format
    
    Returns:
        Daily attendance report dictionary
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_date_string(date)
    validate_attendance_records(records)
    
    daily_records = filter_records_by_date(records, date)
    
    method_counts = Counter(record['method'] for record in daily_records)
    unique_users = len(set(record['user_id'] for record in daily_records))
    
    return {
        'date': date,
        'total_present': unique_users,
        'total_records': len(daily_records),
        'attendance_by_method': dict(method_counts),
        'methods': list(method_counts.keys()),
        'method_breakdown': {
            'FINGERPRINT': method_counts.get('FINGERPRINT', 0),
            'FACE': method_counts.get('FACE', 0)
        }
    }


def generate_user_summary(
    records: List[AttendanceRecord],
    user_id: str
) -> Dict[str, Any]:
    """
    Generate attendance summary for specific user.
    
    Args:
        records: List of attendance records
        user_id: User identifier
    
    Returns:
        User attendance summary dictionary
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_user_id(user_id)
    validate_attendance_records(records)
    
    user_records = filter_records_by_user(records, user_id)
    
    if not user_records:
        return {
            'user_id': user_id,
            'total_days_present': 0,
            'last_attendance_timestamp': None,
            'methods_used': [],
            'attendance_dates': []
        }
    
    attendance_dates = [
        extract_date_from_timestamp(record['timestamp'])
        for record in user_records
    ]
    unique_dates = sorted(list(set(attendance_dates)))
    
    last_timestamp = max(
        record['timestamp'] for record in user_records
    )
    
    methods_used = list(set(record['method'] for record in user_records))
    
    return {
        'user_id': user_id,
        'total_days_present': len(unique_dates),
        'total_records': len(user_records),
        'last_attendance_timestamp': last_timestamp,
        'methods_used': methods_used,
        'attendance_dates': unique_dates,
        'first_attendance_timestamp': min(
            record['timestamp'] for record in user_records
        )
    }


def generate_attendance_trends(
    records: List[AttendanceRecord]
) -> List[Dict[str, Any]]:
    """
    Generate attendance trend data aggregated by date.
    
    Args:
        records: List of attendance records
    
    Returns:
        List of date-wise attendance counts sorted by date
    
    Raises:
        ValueError: If records are invalid
    """
    validate_attendance_records(records)
    
    date_counts = defaultdict(lambda: {'count': 0, 'users': set()})
    
    for record in records:
        date = extract_date_from_timestamp(record['timestamp'])
        date_counts[date]['count'] += 1
        date_counts[date]['users'].add(record['user_id'])
    
    trend_data = []
    for date in sorted(date_counts.keys()):
        trend_data.append({
            'date': date,
            'total_records': date_counts[date]['count'],
            'unique_users': len(date_counts[date]['users']),
            'user_ids': list(date_counts[date]['users'])
        })
    
    return trend_data


def generate_method_distribution(
    records: List[AttendanceRecord]
) -> Dict[str, Any]:
    """
    Generate distribution of attendance methods.
    
    Args:
        records: List of attendance records
    
    Returns:
        Method distribution statistics
    
    Raises:
        ValueError: If records are invalid
    """
    validate_attendance_records(records)
    
    method_counts = Counter(record['method'] for record in records)
    total_records = len(records)
    
    distribution = {}
    for method, count in method_counts.items():
        distribution[method] = {
            'count': count,
            'percentage': round((count / total_records) * 100, 2) if total_records > 0 else 0
        }
    
    return {
        'total_records': total_records,
        'method_distribution': distribution,
        'methods': list(method_counts.keys())
    }


def generate_monthly_summary(
    records: List[AttendanceRecord],
    year: int,
    month: int
) -> Dict[str, Any]:
    """
    Generate monthly attendance summary.
    
    Args:
        records: List of attendance records
        year: Year number
        month: Month number (1-12)
    
    Returns:
        Monthly attendance summary
    
    Raises:
        ValueError: If inputs are invalid
    """
    if not isinstance(year, int) or year < 2000 or year > 2100:
        raise ValueError("Invalid year: must be integer between 2000 and 2100")
    
    if not isinstance(month, int) or month < 1 or month > 12:
        raise ValueError("Invalid month: must be integer between 1 and 12")
    
    validate_attendance_records(records)
    
    month_records = []
    for record in records:
        try:
            dt = datetime.fromisoformat(record['timestamp'].replace('Z', '+00:00'))
            if dt.year == year and dt.month == month:
                month_records.append(record)
        except (ValueError, AttributeError):
            continue
    
    if not month_records:
        return {
            'year': year,
            'month': month,
            'total_days_present': 0,
            'unique_users': 0,
            'total_records': 0,
            'daily_breakdown': []
        }
    
    daily_counts = defaultdict(lambda: {'users': set(), 'records': []})
    for record in month_records:
        date = extract_date_from_timestamp(record['timestamp'])
        daily_counts[date]['users'].add(record['user_id'])
        daily_counts[date]['records'].append(record)
    
    daily_breakdown = []
    for date in sorted(daily_counts.keys()):
        daily_breakdown.append({
            'date': date,
            'unique_users': len(daily_counts[date]['users']),
            'total_records': len(daily_counts[date]['records'])
        })
    
    unique_users = len(set(record['user_id'] for record in month_records))
    unique_dates = len(set(extract_date_from_timestamp(record['timestamp']) for record in month_records))
    
    return {
        'year': year,
        'month': month,
        'total_days_present': unique_dates,
        'unique_users': unique_users,
        'total_records': len(month_records),
        'daily_breakdown': daily_breakdown
    }
