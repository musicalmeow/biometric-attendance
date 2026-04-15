from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from api.controllers.biometric_controller import (
    enroll_biometric,
    verify_biometric,
    perform_liveness_check,
    get_biometric_status,
    update_biometric_template,
    delete_biometric_data,
    get_enrollment_history,
    validate_biometric_quality,
    get_device_status
)

# Create biometric blueprint
biometric_bp = Blueprint('biometric', __name__, url_prefix='/biometric')


@biometric_bp.route('/enroll', methods=['POST'])
@jwt_required()
def enroll_biometric_endpoint():
    """
    Enroll biometric data for a user.
    
    Endpoint: POST /biometric/enroll
    
    Request Body:
        - biometric_type (str): Type of biometric ('fingerprint' or 'face')
        - biometric_data (str): Base64 encoded biometric data
        - device_id (str): Biometric device identifier
        - quality_score (float, optional): Pre-computed quality score
        - metadata (dict, optional): Additional enrollment metadata
    
    Response:
        - success (bool): Enrollment status
        - enrollment_id (int): Enrollment record ID
        - confidence_score (float): Enrollment confidence
        - quality_score (float): Data quality assessment
        - template_id (str): Generated template identifier
        - message (str): Status message
    
    Status Codes:
        - 201: Biometric enrolled successfully
        - 400: Invalid biometric data
        - 401: Unauthorized access
        - 409: Biometric already enrolled
        - 422: Low quality biometric data
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return enroll_biometric(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to enroll biometric data',
            'error': str(e)
        }), 500


@biometric_bp.route('/verify', methods=['POST'])
@jwt_required()
def verify_biometric_endpoint():
    """
    Verify biometric identity for authentication.
    
    Endpoint: POST /biometric/verify
    
    Request Body:
        - biometric_type (str): Type of biometric ('fingerprint' or 'face')
        - biometric_data (str): Base64 encoded biometric data
        - device_id (str): Biometric device identifier
        - user_id (int, optional): Specific user verification
        - verification_mode (str): '1:1' or '1:N' verification
    
    Response:
        - success (bool): Verification status
        - verified (bool): Identity verification result
        - confidence_score (float): Match confidence score
        - user_id (int): Matched user ID (if verified)
        - match_score (float): Detailed match score
        - processing_time (float): Verification processing time
    
    Status Codes:
        - 200: Verification completed successfully
        - 400: Invalid biometric data
        - 401: Unauthorized access
        - 404: No matching biometric found
        - 422: Low quality biometric data
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return verify_biometric(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to verify biometric identity',
            'error': str(e)
        }), 500


@biometric_bp.route('/face/liveness', methods=['POST'])
@jwt_required()
def face_liveness_check():
    """
    Perform face liveness detection to prevent spoofing.
    
    Endpoint: POST /biometric/face/liveness
    
    Request Body:
        - face_data (str): Base64 encoded face image
        - challenge_type (str): Type of liveness challenge
        - sequence_data (list, optional): Sequence of face images for challenge
        - device_id (str): Camera device identifier
    
    Response:
        - success (bool): Liveness check status
        - live (bool): Liveness detection result
        - confidence_score (float): Liveness confidence
        - challenge_passed (bool): Challenge completion status
        - anti_spoof_score (float): Anti-spoofing confidence
        - processing_time (float): Liveness check processing time
    
    Status Codes:
        - 200: Liveness check completed
        - 400: Invalid face data
        - 401: Unauthorized access
        - 422: Low quality face image
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return perform_liveness_check(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to perform liveness check',
            'error': str(e)
        }), 500


@biometric_bp.route('/status', methods=['GET'])
@jwt_required()
def biometric_status():
    """
    Get biometric enrollment status for a user.
    
    Endpoint: GET /biometric/status
    
    Query Parameters:
        - user_id (int, optional): Status for specific user (admin only)
        - biometric_type (str, optional): Filter by biometric type
    
    Response:
        - user_id (int): User identifier
        - fingerprint_enrolled (bool): Fingerprint enrollment status
        - face_enrolled (bool): Face enrollment status
        - enrollment_date (str): Last enrollment timestamp
        - template_count (int): Number of stored templates
        - quality_scores (dict): Quality scores for enrolled templates
        - device_info (dict): Device information
    
    Status Codes:
        - 200: Status retrieved successfully
        - 401: Unauthorized access
        - 404: User not found
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_biometric_status(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve biometric status',
            'error': str(e)
        }), 500


@biometric_bp.route('/template', methods=['PUT'])
@jwt_required()
def update_biometric_template_endpoint():
    """
    Update existing biometric template.
    
    Endpoint: PUT /biometric/template
    
    Request Body:
        - template_id (str): Template identifier to update
        - biometric_data (str): New biometric data
        - biometric_type (str): Type of biometric
        - device_id (str): Device identifier
        - update_reason (str): Reason for template update
    
    Response:
        - success (bool): Template update status
        - template_id (str): Updated template identifier
        - confidence_score (float): Update confidence
        - quality_score (float): New template quality
        - previous_version (str): Previous template version
    
    Status Codes:
        - 200: Template updated successfully
        - 400: Invalid template data
        - 401: Unauthorized access
        - 404: Template not found
        - 422: Low quality biometric data
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return update_biometric_template(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to update biometric template',
            'error': str(e)
        }), 500


@biometric_bp.route('/data', methods=['DELETE'])
@jwt_required()
def delete_biometric_data_endpoint():
    """
    Delete biometric data for a user.
    
    Endpoint: DELETE /biometric/data
    
    Request Body:
        - biometric_type (str): Type of biometric to delete
        - user_id (int, optional): Target user (admin only)
        - delete_reason (str): Reason for deletion
        - confirm_deletion (bool): Confirmation flag
    
    Response:
        - success (bool): Deletion status
        - deleted_templates (int): Number of deleted templates
        - deletion_timestamp (str): Deletion timestamp
        - backup_status (str): Backup creation status
    
    Status Codes:
        - 200: Biometric data deleted successfully
        - 400: Invalid deletion request
        - 401: Unauthorized access
        - 403: Insufficient permissions
        - 404: No biometric data found
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return delete_biometric_data(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to delete biometric data',
            'error': str(e)
        }), 500


@biometric_bp.route('/enrollment/history', methods=['GET'])
@jwt_required()
def enrollment_history():
    """
    Get biometric enrollment history for a user.
    
    Endpoint: GET /biometric/enrollment/history
    
    Query Parameters:
        - user_id (int, optional): History for specific user (admin only)
        - biometric_type (str, optional): Filter by biometric type
        - start_date (str): Start date for history
        - end_date (str): End date for history
        - page (int): Page number for pagination
        - limit (int): Records per page
    
    Response:
        - enrollment_records (list): List of enrollment records
        - total_records (int): Total number of records
        - page (int): Current page number
        - limit (int): Records per page
        - statistics (dict): Enrollment statistics
    
    Status Codes:
        - 200: History retrieved successfully
        - 401: Unauthorized access
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_enrollment_history(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve enrollment history',
            'error': str(e)
        }), 500


@biometric_bp.route('/quality/validate', methods=['POST'])
@jwt_required()
def validate_biometric_quality_endpoint():
    """
    Validate biometric data quality before enrollment.
    
    Endpoint: POST /biometric/quality/validate
    
    Request Body:
        - biometric_type (str): Type of biometric
        - biometric_data (str): Base64 encoded biometric data
        - device_id (str): Device identifier
        - validation_level (str): Quality validation level
    
    Response:
        - success (bool): Validation status
        - quality_score (float): Overall quality score
        - quality_metrics (dict): Detailed quality metrics
        - passes_threshold (bool): Meets minimum quality threshold
        - recommendations (list): Quality improvement recommendations
    
    Status Codes:
        - 200: Quality validation completed
        - 400: Invalid biometric data
        - 401: Unauthorized access
        - 422: Below quality threshold
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        data = request.get_json()
        return validate_biometric_quality(current_user_id, data)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to validate biometric quality',
            'error': str(e)
        }), 500


@biometric_bp.route('/device/status', methods=['GET'])
@jwt_required()
def device_status():
    """
    Get status of biometric devices.
    
    Endpoint: GET /biometric/device/status
    
    Query Parameters:
        - device_id (str, optional): Specific device status
        - device_type (str, optional): Filter by device type
    
    Response:
        - devices (list): List of device status objects
        - online_devices (int): Number of online devices
        - offline_devices (int): Number of offline devices
        - last_check (str): Last device check timestamp
    
    Status Codes:
        - 200: Device status retrieved successfully
        - 401: Unauthorized access
        - 500: Internal server error
    """
    try:
        current_user_id = get_jwt_identity()
        params = request.args.to_dict()
        return get_device_status(current_user_id, params)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to retrieve device status',
            'error': str(e)
        }), 500
