import os

# Fingerprint Recognition Thresholds
# Match threshold: Higher values increase security but may reduce convenience
# Typical range: 0.70-0.95, where 0.85 balances FAR (False Acceptance Rate) and FRR (False Rejection Rate)
FINGERPRINT_MATCH_THRESHOLD = float(os.environ.get('FINGERPRINT_MATCH_THRESHOLD', 0.85))

# Maximum retry attempts before locking out
# Prevents brute force attempts while allowing legitimate retry scenarios
FINGERPRINT_MAX_RETRIES = int(os.environ.get('FINGERPRINT_MAX_RETRIES', 3))

# Timeout for fingerprint capture in seconds
FINGERPRINT_CAPTURE_TIMEOUT = int(os.environ.get('FINGERPRINT_CAPTURE_TIMEOUT', 30))

# Minimum quality score for fingerprint image
# Ensures only clear, usable prints are processed
FINGERPRINT_MIN_QUALITY = float(os.environ.get('FINGERPRINT_MIN_QUALITY', 0.70))

# Face Recognition Thresholds
# Match threshold: Higher values reduce false positives but may increase false negatives
# Typical range: 0.80-0.98, where 0.90 provides good security-usability balance
FACE_MATCH_THRESHOLD = float(os.environ.get('FACE_MATCH_THRESHOLD', 0.90))

# Liveness detection threshold to prevent photo/video attacks
# Higher values make spoofing more difficult but may affect legitimate users
FACE_LIVENESS_THRESHOLD = float(os.environ.get('FACE_LIVENESS_THRESHOLD', 0.75))

# Maximum retry attempts for face recognition
FACE_MAX_RETRIES = int(os.environ.get('FACE_MAX_RETRIES', 3))

# Timeout for face capture in seconds
FACE_CAPTURE_TIMEOUT = int(os.environ.get('FACE_CAPTURE_TIMEOUT', 15))

# Minimum face size as percentage of image frame
# Ensures face is large enough for accurate recognition
FACE_MIN_SIZE_PERCENT = float(os.environ.get('FACE_MIN_SIZE_PERCENT', 0.15))

# Multi-Modal Biometric Policy
# Primary authentication method
FINGERPRINT_PRIMARY = os.environ.get('FINGERPRINT_PRIMARY', 'True').lower() == 'true'

# Enable fallback to face recognition when fingerprint fails
FACE_FALLBACK_ENABLED = os.environ.get('FACE_FALLBACK_ENABLED', 'True').lower() == 'true'

# Require both methods for high-security operations
DUAL_FACTOR_REQUIRED = os.environ.get('DUAL_FACTOR_REQUIRED', 'False').lower() == 'true'

# Security Policy Configuration
# Lockout duration in minutes after max retries
LOCKOUT_DURATION_MINUTES = int(os.environ.get('LOCKOUT_DURATION_MINUTES', 15))

# Grace period between authentication attempts in seconds
ATTEMPT_COOLDOWN_SECONDS = int(os.environ.get('ATTEMPT_COOLDOWN_SECONDS', 5))

# Maximum failed attempts before temporary lockout
MAX_FAILED_ATTEMPTS = int(os.environ.get('MAX_FAILED_ATTEMPTS', 5))

# Biometric Data Quality Standards
# Minimum image resolution for face recognition
FACE_MIN_RESOLUTION = tuple(map(int, os.environ.get('FACE_MIN_RESOLUTION', '640,480').split(',')))

# Minimum fingerprint image resolution
FINGERPRINT_MIN_RESOLUTION = tuple(map(int, os.environ.get('FINGERPRINT_MIN_RESOLUTION', '500,500').split(',')))

# Maximum acceptable age of biometric template in days
TEMPLATE_MAX_AGE_DAYS = int(os.environ.get('TEMPLATE_MAX_AGE_DAYS', 365))

# Performance and Reliability Settings
# Maximum processing time per biometric operation in seconds
MAX_PROCESSING_TIME = int(os.environ.get('MAX_PROCESSING_TIME', 10))

# Confidence score below which system recommends re-enrollment
REENROLLMENT_THRESHOLD = float(os.environ.get('REENROLLMENT_THRESHOLD', 0.60))

# Maximum concurrent biometric processing requests
MAX_CONCURRENT_REQUESTS = int(os.environ.get('MAX_CONCURRENT_REQUESTS', 5))

# Environmental Adaptation Settings
# Enable adaptive thresholds based on lighting conditions
ADAPTIVE_LIGHTING_ENABLED = os.environ.get('ADAPTIVE_LIGHTING_ENABLED', 'True').lower() == 'true'

# Enable adaptive thresholds based on environmental factors
ADAPTIVE_THRESHOLDS_ENABLED = os.environ.get('ADAPTIVE_THRESHOLDS_ENABLED', 'False').lower() == 'true'

# Lighting condition adjustment factor
LIGHTING_ADJUSTMENT_FACTOR = float(os.environ.get('LIGHTING_ADJUSTMENT_FACTOR', 0.10))

# FAR/FRR Trade-off Configuration
# False Acceptance Rate target (0.001 = 0.1%)
TARGET_FAR = float(os.environ.get('TARGET_FAR', 0.001))

# False Rejection Rate target (0.01 = 1%)
TARGET_FRR = float(os.environ.get('TARGET_FRR', 0.01))

# Security level: 'low', 'medium', 'high', 'critical'
SECURITY_LEVEL = os.environ.get('SECURITY_LEVEL', 'medium')

# Threshold adjustments based on security level
SECURITY_THRESHOLD_ADJUSTMENTS = {
    'low': -0.10,      # More permissive
    'medium': 0.00,     # Standard
    'high': 0.10,       # More strict
    'critical': 0.15     # Maximum security
}

# Get adjusted threshold based on security level
def get_adjusted_threshold(base_threshold, security_level=None):
    """
    Adjust biometric threshold based on security level.
    
    Args:
        base_threshold: Base threshold value (0.0-1.0)
        security_level: Security level override
    
    Returns:
        Adjusted threshold value
    """
    if security_level is None:
        security_level = SECURITY_LEVEL
    
    adjustment = SECURITY_THRESHOLD_ADJUSTMENTS.get(security_level, 0.0)
    adjusted = base_threshold + adjustment
    
    # Ensure threshold stays within valid range
    return max(0.0, min(1.0, adjusted))

# Environment-specific threshold overrides
ENVIRONMENT_THRESHOLDS = {
    'development': {
        'fingerprint_match': 0.75,
        'face_match': 0.80,
        'face_liveness': 0.65
    },
    'testing': {
        'fingerprint_match': 0.50,
        'face_match': 0.50,
        'face_liveness': 0.50
    },
    'production': {
        'fingerprint_match': 0.90,
        'face_match': 0.95,
        'face_liveness': 0.80
    }
}

def get_environment_threshold(threshold_type, environment=None):
    """
    Get environment-specific threshold value.
    
    Args:
        threshold_type: Type of threshold ('fingerprint_match', 'face_match', 'face_liveness')
        environment: Environment override
    
    Returns:
        Environment-specific threshold value
    """
    if environment is None:
        environment = os.environ.get('FLASK_ENV', 'development')
    
    env_thresholds = ENVIRONMENT_THRESHOLDS.get(environment, {})
    return env_thresholds.get(threshold_type)