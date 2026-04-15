from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from api.controllers.attendance_controller import (
    mark_attendance,
    get_attendance_status,
    get_attendance_history,
    get_attendance_summary,
    update_attendance_record,
    get_daily_attendance_report,
    get_monthly_attendance_report,
    export_attendance_history
)

# Create attendance blueprint
attendance_bp = Blueprint('attendance', __name__, url_prefix='/attendance')


@attendance_bp.route('/mark', methods=['POST'])
@jwt_required()
def mark_attendance_endpoint():
    """
    Mark attendance using biometric input.
    
    Endpoint: POST /attendance/mark
    
    Request Body:
        - biometric_type (str): Type of biometric ('fingerprint' or 'face')
        - biometric_data (str): Base64 encoded biometric data
        - location (str, optional): Attendance location
        - device_id (str): Biometric device identifier
        - timestamp (str, optional): Custom timestamp
    
    Response:
        - success (bool): Attendance marking status
        - attendance_id (int): Attendance record ID
        - confidence_score (float): Biometric match confidence
        - timestamp (str): Attendance timestamp
        - status (str): Attendance status (present, late, absent)
    
    Status Codes:
        - 201: Attendance marked successfully
        - 400: Invalid biometric data
        - 401: Unauthorized access
        - 409: Duplicate attendance
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return mark_attendance(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to mark attendance',
            'error': str(e)
        }), 500


@attendance_bp.route('/status', methods=['GET'])
@jwt_required()
def attendance_status():
    """
    Returns today's attendance status for a user.
    
    Endpoint: GET /attendance/status
    
    Query Parameters:
        - user_id (int, optional): Get status for specific user (admin only)
        - date (str, optional): Specific date (YYYY-MM-DD, default: today)
    
    Response:
        - status (str): Attendance status (present, absent, late, not_marked)
        - check_in_time (str): Check-in timestamp
        - check_out_time (str): Check-out timestamp
        - confidence_score (float): Biometric confidence
        - location (str): Attendance location
        - device_id (str): Device used for marking
    
    Status Codes:
        - 200: Status retrieved successfully
        - 401: Unauthorized access
        - 404: Attendance record not found
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_attendance_status(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve attendance status',
            'error': str(e)
        }), 500


@attendance_bp.route('/history', methods=['GET'])
@jwt_required()
def attendance_history():
    """
    Returns attendance history based on date range.
    
    Endpoint: GET /attendance/history
    
    Query Parameters:
        - start_date (str): Start date (YYYY-MM-DD)
        - end_date (str): End date (YYYY-MM-DD)
        - user_id (int, optional): History for specific user (admin only)
        - page (int): Page number for pagination
        - limit (int): Records per page
        - status (str, optional): Filter by attendance status
    
    Response:
        - attendance_records (list): List of attendance records
        - total_records (int): Total number of records
        - page (int): Current page number
        - limit (int): Records per page
        - statistics (dict): Attendance statistics for period
    
    Status Codes:
        - 200: History retrieved successfully
        - 400: Invalid date range
        - 401: Unauthorized access
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_attendance_history(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve attendance history',
            'error': str(e)
        }), 500


@attendance_bp.route('/summary', methods=['GET'])
@jwt_required()
def attendance_summary():
    """
    Get attendance summary for a specific period.
    
    Endpoint: GET /attendance/summary
    
    Query Parameters:
        - period (str): Summary period ('daily', 'weekly', 'monthly')
        - start_date (str): Start date for custom period
        - end_date (str): End date for custom period
        - user_id (int, optional): Summary for specific user (admin only)
    
    Response:
        - summary (dict): Attendance summary statistics
        - present_days (int): Number of days present
        - absent_days (int): Number of days absent
        - late_days (int): Number of days late
        - attendance_percentage (float): Attendance percentage
        - trends (list): Attendance trend data
    
    Status Codes:
        - 200: Summary retrieved successfully
        - 400: Invalid period parameters
        - 401: Unauthorized access
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_attendance_summary(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve attendance summary',
            'error': str(e)
        }), 500


@attendance_bp.route('/record/<int:attendance_id>', methods=['PUT'])
@jwt_required()
def update_attendance_record_endpoint(attendance_id):
    """
    Update an existing attendance record.
    
    Endpoint: PUT /attendance/record/<attendance_id>
    
    Path Parameters:
        - attendance_id (int): ID of attendance record to update
    
    Request Body:
        - check_out_time (str, optional): Check-out timestamp
        - status (str, optional): Updated attendance status
        - notes (str, optional): Attendance notes
        - location (str, optional): Updated location
    
    Response:
        - success (bool): Update status
        - attendance_record (dict): Updated attendance record
        - message (str): Status message
    
    Status Codes:
        - 200: Record updated successfully
        - 400: Invalid update data
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 404: Attendance record not found
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return update_attendance_record(current_user_id, attendance_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to update attendance record',
            'error': str(e)
        }), 500


@attendance_bp.route('/daily-report', methods=['GET'])
@jwt_required()
def daily_attendance_report():
    """
    Get daily attendance report for all users.
    
    Endpoint: GET /attendance/daily-report
    
    Query Parameters:
        - date (str, optional): Specific date (YYYY-MM-DD, default: today)
        - department (str, optional): Filter by department
        - include_absent (bool): Include absent users in report
    
    Response:
        - date (str): Report date
        - total_users (int): Total number of users
        - present_count (int): Number of users present
        - absent_count (int): Number of users absent
        - late_count (int): Number of users late
        - attendance_records (list): Detailed attendance records
    
    Status Codes:
        - 200: Daily report generated successfully
        - 400: Invalid date format
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_daily_attendance_report(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to generate daily report',
            'error': str(e)
        }), 500


@attendance_bp.route('/monthly-report', methods=['GET'])
@jwt_required()
def monthly_attendance_report():
    """
    Get monthly attendance report with statistics.
    
    Endpoint: GET /attendance/monthly-report
    
    Query Parameters:
        - month (str, optional): Month (YYYY-MM, default: current month)
        - department (str, optional): Filter by department
        - user_id (int, optional): Report for specific user
    
    Response:
        - month (str): Report month
        - working_days (int): Total working days
        - present_days (int): Days present
        - absent_days (int): Days absent
        - late_days (int): Days late
        - attendance_percentage (float): Monthly attendance percentage
        - daily_breakdown (list): Day-by-day attendance data
    
    Status Codes:
        - 200: Monthly report generated successfully
        - 400: Invalid month format
        - 401: Unauthorized access
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_monthly_attendance_report(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to generate monthly report',
            'error': str(e)
        }), 500


@attendance_bp.route('/export', methods=['POST'])
@jwt_required()
def export_attendance_history_endpoint():
    """
    Export attendance history in various formats.
    
    Endpoint: POST /attendance/export
    
    Request Body:
        - format (str): Export format (csv, excel, pdf)
        - start_date (str): Export start date
        - end_date (str): Export end date
        - include_fields (list): Fields to include in export
        - filters (dict): Additional filters
    
    Response:
        - success (bool): Export status
        - download_url (str): URL to download exported file
        - file_info (dict): File information
        - record_count (int): Number of records exported
    
    Status Codes:
        - 200: Export completed successfully
        - 400: Invalid export parameters
        - 401: Unauthorized access
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return export_attendance_history(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to export attendance history',
            'error': str(e)
        }), 500