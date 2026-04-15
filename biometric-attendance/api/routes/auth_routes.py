from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from api.controllers.auth_controller import (
    login_user,
    logout_user,
    refresh_token,
    validate_session
)

# Create authentication blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    Authenticate user and generate access token.
    
    Endpoint: POST /auth/login
    
    Request Body:
        - username (str): User username or email
        - password (str): User password
        - remember_me (bool, optional): Extend token expiry
    
    Response:
        - success (bool): Authentication status
        - access_token (str): JWT access token
        - refresh_token (str): JWT refresh token
        - user (dict): User information
        - expires_in (int): Token expiry time in seconds
    
    Status Codes:
        - 200: Successful authentication
        - 401: Invalid credentials
        - 400: Invalid request format
        - 429: Too many login attempts
        - 500: Internal server error
    """
    try:
        data = request.get_json()
        return login_user(data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Invalid request format',
            'error': str(e)
        }), 400


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """
    Invalidate user session and token.
    
    Endpoint: POST /auth/logout
    
    Headers:
        - Authorization: Bearer <access_token>
    
    Response:
        - success (bool): Logout status
        - message (str): Status message
    
    Status Codes:
        - 200: Successful logout
        - 401: Invalid or expired token
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        return logout_user(current_user_id)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Logout failed',
            'error': str(e)
        }), 500


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """
    Refresh access token using refresh token.
    
    Endpoint: POST /auth/refresh
    
    Headers:
        - Authorization: Bearer <refresh_token>
    
    Response:
        - success (bool): Token refresh status
        - access_token (str): New JWT access token
        - expires_in (int): Token expiry time in seconds
    
    Status Codes:
        - 200: Successful token refresh
        - 401: Invalid or expired refresh token
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        return refresh_token(current_user_id)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Token refresh failed',
            'error': str(e)
        }), 500


@auth_bp.route('/validate', methods=['GET'])
@jwt_required()
def validate_session():
    """
    Validate current user session and token.
    
    Endpoint: GET /auth/validate
    
    Headers:
        - Authorization: Bearer <access_token>
    
    Response:
        - success (bool): Session validation status
        - valid (bool): Token validity
        - user (dict): User information
        - expires_in (int): Time until token expiry
    
    Status Codes:
        - 200: Session is valid
        - 401: Invalid or expired token
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        return validate_session(current_user_id)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Session validation failed',
            'error': str(e)
        }), 500


@auth_bp.route('/biometric-login', methods=['POST'])
def biometric_login():
    """
    Authenticate user using biometric data.
    
    Endpoint: POST /auth/biometric-login
    
    Request Body:
        - biometric_type (str): Type of biometric ('fingerprint' or 'face')
        - biometric_data (str): Base64 encoded biometric data
        - user_id (int, optional): User identifier for verification
        - device_id (str): Biometric device identifier
    
    Response:
        - success (bool): Authentication status
        - access_token (str): JWT access token
        - refresh_token (str): JWT refresh token
        - user (dict): User information
        - confidence_score (float): Biometric match confidence
    
    Status Codes:
        - 200: Successful biometric authentication
        - 401: Biometric authentication failed
        - 400: Invalid request format
        - 429: Too many attempts
        - 500: Internal server error
    """
    try:
        data = request.get_json()
        return login_user(data, biometric=True)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Invalid biometric request format',
            'error': str(e)
        }), 400


@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """
    Change user password.
    
    Endpoint: POST /auth/change-password
    
    Headers:
        - Authorization: Bearer <access_token>
    
    Request Body:
        - current_password (str): Current password
        - new_password (str): New password
        - confirm_password (str): Confirm new password
    
    Response:
        - success (bool): Password change status
        - message (str): Status message
    
    Status Codes:
        - 200: Password changed successfully
        - 400: Invalid request format or password mismatch
        - 401: Invalid current password
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return login_user(data, user_id=current_user_id, action='change_password')
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Password change failed',
            'error': str(e)
        }), 400


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """
    Initiate password reset process.
    
    Endpoint: POST /auth/forgot-password
    
    Request Body:
        - email (str): User email address
        - username (str, optional): Username as alternative
    
    Response:
        - success (bool): Reset initiation status
        - message (str): Status message
        - reset_token (str): Password reset token (if successful)
    
    Status Codes:
        - 200: Reset email sent successfully
        - 400: Invalid request format
        - 404: User not found
        - 429: Too many reset attempts
        - 500: Internal server error
    """
    try:
        data = request.get_json()
        return login_user(data, action='forgot_password')
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Password reset initiation failed',
            'error': str(e)
        }), 400


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """
    Complete password reset using reset token.
    
    Endpoint: POST /auth/reset-password
    
    Request Body:
        - reset_token (str): Password reset token
        - new_password (str): New password
        - confirm_password (str): Confirm new password
    
    Response:
        - success (bool): Password reset status
        - message (str): Status message
    
    Status Codes:
        - 200: Password reset successfully
        - 400: Invalid request format or token
        - 401: Invalid or expired reset token
        - 500: Internal server error
    """
    try:
        data = request.get_json()
        return login_user(data, action='reset_password')
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Password reset failed',
            'error': str(e)
        }), 400