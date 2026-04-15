from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from api.controllers.admin_controller import (
    list_users,
    create_user,
    delete_user,
    get_attendance_reports,
    get_user_details,
    update_user,
    get_system_stats,
    export_attendance_data,
    manage_user_permissions
)

# Create admin blueprint
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def users():
    """
    List all users in the system.
    
    Endpoint: GET /admin/users
    
    Query Parameters:
        - page (int): Page number for pagination
        - limit (int): Number of users per page
        - search (str): Search term for username/email
        - role (str): Filter by user role
        - status (str): Filter by user status
    
    Response:
        - users (list): List of user objects
        - total (int): Total number of users
        - page (int): Current page number
        - limit (int): Users per page
    
    Status Codes:
        - 200: Users retrieved successfully
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return list_users(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve users',
            'error': str(e)
        }), 500


@admin_bp.route('/users', methods=['POST'])
@jwt_required()
def create_new_user():
    """
    Create a new user account.
    
    Endpoint: POST /admin/users
    
    Request Body:
        - username (str): Unique username
        - email (str): User email address
        - full_name (str): User full name
        - role (str): User role (admin, user, manager)
        - department (str): Department assignment
        - password (str): Initial password
    
    Response:
        - success (bool): User creation status
        - user (dict): Created user object
        - message (str): Status message
    
    Status Codes:
        - 201: User created successfully
        - 400: Invalid request data
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 409: User already exists
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return create_user(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to create user',
            'error': str(e)
        }), 500


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user_by_id(user_id):
    """
    Delete a user from the system.
    
    Endpoint: DELETE /admin/users/<user_id>
    
    Path Parameters:
        - user_id (int): ID of user to delete
    
    Response:
        - success (bool): User deletion status
        - message (str): Status message
    
    Status Codes:
        - 200: User deleted successfully
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 404: User not found
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        return delete_user(current_user_id, user_id)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to delete user',
            'error': str(e)
        }), 500


@admin_bp.route('/attendance/reports', methods=['GET'])
@jwt_required()
def attendance_reports():
    """
    Fetch aggregated attendance reports.
    
    Endpoint: GET /admin/attendance/reports
    
    Query Parameters:
        - start_date (str): Report start date (YYYY-MM-DD)
        - end_date (str): Report end date (YYYY-MM-DD)
        - department (str): Filter by department
        - user_id (int): Filter by specific user
        - report_type (str): Type of report (summary, detailed, trends)
    
    Response:
        - report_data (dict): Aggregated attendance data
        - statistics (dict): Attendance statistics
        - trends (list): Trend analysis data
    
    Status Codes:
        - 200: Report generated successfully
        - 400: Invalid date range
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_attendance_reports(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to generate reports',
            'error': str(e)
        }), 500


@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """
    Get detailed information about a specific user.
    
    Endpoint: GET /admin/users/<user_id>
    
    Path Parameters:
        - user_id (int): ID of user to retrieve
    
    Response:
        - user (dict): User details
        - attendance_stats (dict): User attendance statistics
        - biometric_status (dict): Biometric enrollment status
    
    Status Codes:
        - 200: User details retrieved successfully
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 404: User not found
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        return get_user_details(current_user_id, user_id)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve user details',
            'error': str(e)
        }), 500


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user_by_id(user_id):
    """
    Update user information.
    
    Endpoint: PUT /admin/users/<user_id>
    
    Path Parameters:
        - user_id (int): ID of user to update
    
    Request Body:
        - full_name (str, optional): Updated full name
        - email (str, optional): Updated email
        - role (str, optional): Updated role
        - department (str, optional): Updated department
        - status (str, optional): Updated account status
    
    Response:
        - success (bool): User update status
        - user (dict): Updated user object
        - message (str): Status message
    
    Status Codes:
        - 200: User updated successfully
        - 400: Invalid request data
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 404: User not found
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return update_user(current_user_id, user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to update user',
            'error': str(e)
        }), 500


@admin_bp.route('/system/stats', methods=['GET'])
@jwt_required()
def system_statistics():
    """
    Get system-wide statistics and metrics.
    
    Endpoint: GET /admin/system/stats
    
    Response:
        - total_users (int): Total number of users
        - active_users (int): Currently active users
        - today_attendance (dict): Today's attendance summary
        - system_health (dict): System health metrics
        - biometric_stats (dict): Biometric system statistics
    
    Status Codes:
        - 200: Statistics retrieved successfully
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        return get_system_stats(current_user_id)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve system statistics',
            'error': str(e)
        }), 500


@admin_bp.route('/attendance/export', methods=['POST'])
@jwt_required()
def export_attendance():
    """
    Export attendance data in various formats.
    
    Endpoint: POST /admin/attendance/export
    
    Request Body:
        - format (str): Export format (csv, excel, pdf)
        - start_date (str): Export start date
        - end_date (str): Export end date
        - filters (dict): Additional filters
        - include_fields (list): Fields to include in export
    
    Response:
        - success (bool): Export status
        - download_url (str): URL to download exported file
        - file_info (dict): File information
        - record_count (int): Number of records exported
    
    Status Codes:
        - 200: Export completed successfully
        - 400: Invalid export parameters
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return export_attendance_data(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to export attendance data',
            'error': str(e)
        }), 500


@admin_bp.route('/users/<int:user_id>/permissions', methods=['PUT'])
@jwt_required()
def manage_permissions(user_id):
    """
    Manage user permissions and access rights.
    
    Endpoint: PUT /admin/users/<user_id>/permissions
    
    Path Parameters:
        - user_id (int): ID of user to manage permissions
    
    Request Body:
        - permissions (dict): Permission settings
        - role (str, optional): Updated role
        - access_level (str): Access level restrictions
        - biometric_access (bool): Biometric system access
    
    Response:
        - success (bool): Permission update status
        - permissions (dict): Updated permissions
        - message (str): Status message
    
    Status Codes:
        - 200: Permissions updated successfully
        - 400: Invalid permission data
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 404: User not found
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return manage_user_permissions(current_user_id, user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to update user permissions',
            'error': str(e)
        }), 500
