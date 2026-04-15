from functools import wraps
from flask import request, jsonify
from typing import Dict, Optional, Callable, Any


def validate_token(token: str) -> Optional[Dict[str, str]]:
    """Stub function for token validation."""
    if token == "valid_admin_token":
        return {"user_id": "admin_001", "role": "ADMIN"}
    elif token == "valid_user_token":
        return {"user_id": "user_001", "role": "USER"}
    return None


def create_error_response(message: str, status_code: int) -> tuple:
    """Create standardized error response."""
    response = {
        "success": False,
        "message": message
    }
    return jsonify(response), status_code


def extract_token_from_request() -> Optional[str]:
    """Extract token from Authorization header."""
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return None
    
    if not auth_header.startswith('Bearer '):
        return None
    
    return auth_header[7:]


def attach_user_context(user_info: Dict[str, str]) -> None:
    """Attach authenticated user information to request context."""
    if not hasattr(request, 'context'):
        request.context = {}
    request.context.update(user_info)


def require_auth(f: Callable) -> Callable:
    """
    Authentication middleware decorator.
    
    Requires valid token in Authorization header.
    Attaches user information to request.context.
    
    Args:
        f: Function to be decorated
    
    Returns:
        Decorated function with authentication check
    """
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        token = extract_token_from_request()
        
        if not token:
            return create_error_response("Missing authentication token", 401)
        
        if not token.strip():
            return create_error_response("Empty authentication token", 401)
        
        user_info = validate_token(token)
        
        if not user_info:
            return create_error_response("Invalid authentication token", 401)
        
        attach_user_context(user_info)
        
        return f(*args, **kwargs)
    
    return decorated_function


def require_admin(f: Callable) -> Callable:
    """
    Admin authorization middleware decorator.
    
    Requires authentication and ADMIN role.
    Must be used after require_auth.
    
    Args:
        f: Function to be decorated
    
    Returns:
        Decorated function with admin role check
    """
    @wraps(f)
    def decorated_function(*args: Any, **kwargs: Any) -> Any:
        if not hasattr(request, 'context'):
            return create_error_response("Authentication context missing", 401)
        
        user_role = request.context.get('role')
        
        if not user_role:
            return create_error_response("User role not found", 401)
        
        if user_role != 'ADMIN':
            return create_error_response("Insufficient permissions", 403)
        
        return f(*args, **kwargs)
    
    return decorated_function


def get_current_user_id() -> Optional[str]:
    """Get current authenticated user ID from request context."""
    if hasattr(request, 'context'):
        return request.context.get('user_id')
    return None


def get_current_user_role() -> Optional[str]:
    """Get current authenticated user role from request context."""
    if hasattr(request, 'context'):
        return request.context.get('role')
    return None


def is_authenticated() -> bool:
    """Check if current request is authenticated."""
    return hasattr(request, 'context') and 'user_id' in request.context


def is_admin() -> bool:
    """Check if current user has admin role."""
    return get_current_user_role() == 'ADMIN'