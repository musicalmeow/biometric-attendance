import os
import jwt
from datetime import datetime, timezone, timedelta
from typing import Dict, Any


TOKEN_EXPIRATION_MINUTES = 15
TOKEN_ALGORITHM = 'HS256'


class TokenError(Exception):
    """Base exception for token-related errors."""
    pass


class TokenExpiredError(TokenError):
    """Exception raised when token has expired."""
    pass


class TokenInvalidError(TokenError):
    """Exception raised when token is invalid."""
    pass


def get_secret_key() -> str:
    """Get JWT secret key from environment variable."""
    secret_key = os.environ.get('JWT_SECRET_KEY')
    
    if not secret_key:
        raise RuntimeError('JWT_SECRET_KEY environment variable is not set')
    
    if not isinstance(secret_key, str):
        raise RuntimeError('JWT_SECRET_KEY must be a string')
    
    if not secret_key.strip():
        raise RuntimeError('JWT_SECRET_KEY cannot be empty')
    
    return secret_key.strip()


def validate_token_input(token: str) -> None:
    """Validate token input format."""
    if not isinstance(token, str):
        raise TokenInvalidError('Token must be a string')
    
    if not token.strip():
        raise TokenInvalidError('Token cannot be empty')


def generate_token(user_id: str, role: str) -> str:
    """
    Generate JWT access token for user authentication.
    
    Args:
        user_id: Unique user identifier
        role: User role (e.g., 'USER', 'ADMIN')
    
    Returns:
        JWT access token as string
    
    Raises:
        ValueError: If user_id or role is invalid
        RuntimeError: If secret key is not configured
    """
    if not isinstance(user_id, str) or not user_id.strip():
        raise ValueError('User ID must be a non-empty string')
    
    if not isinstance(role, str) or not role.strip():
        raise ValueError('Role must be a non-empty string')
    
    secret_key = get_secret_key()
    
    now = datetime.now(timezone.utc)
    expiration = now + timedelta(minutes=TOKEN_EXPIRATION_MINUTES)
    
    payload = {
        'sub': user_id,
        'role': role,
        'iat': int(now.timestamp()),
        'exp': int(expiration.timestamp())
    }
    
    token = jwt.encode(
        payload,
        secret_key,
        algorithm=TOKEN_ALGORITHM
    )
    
    return token


def verify_token(token: str) -> Dict[str, Any]:
    """
    Verify and decode JWT access token.
    
    Args:
        token: JWT access token to verify
    
    Returns:
        Decoded token payload as dictionary
    
    Raises:
        TokenExpiredError: If token has expired
        TokenInvalidError: If token is invalid or malformed
        RuntimeError: If secret key is not configured
    """
    validate_token_input(token)
    
    secret_key = get_secret_key()
    
    try:
        payload = jwt.decode(
            token,
            secret_key,
            algorithms=[TOKEN_ALGORITHM]
        )
        
        return payload
        
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError('Token has expired')
    except jwt.InvalidTokenError as e:
        raise TokenInvalidError(f'Invalid token: {e}')
    except Exception as e:
        raise TokenInvalidError(f'Token verification failed: {e}')


def is_token_valid(token: str) -> bool:
    """
    Check if token is valid without raising exceptions.
    
    Args:
        token: JWT access token to check
    
    Returns:
        True if token is valid, False otherwise
    """
    try:
        verify_token(token)
        return True
    except TokenError:
        return False


def get_token_payload(token: str) -> Dict[str, Any]:
    """
    Get token payload safely, return empty dict if invalid.
    
    Args:
        token: JWT access token to decode
    
    Returns:
        Token payload as dictionary, empty if invalid
    """
    try:
        return verify_token(token)
    except TokenError:
        return {}
