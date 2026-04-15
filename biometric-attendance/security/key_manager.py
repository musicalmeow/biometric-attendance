import os
import base64
from typing import Optional


def load_encryption_key() -> bytes:
    """
    Load encryption key from environment variable.
    
    Returns:
        Raw encryption key as bytes
    
    Raises:
        RuntimeError: If environment variable is missing or invalid
    """
    key_env = os.environ.get('BIOMETRIC_ENCRYPTION_KEY')
    
    if not key_env:
        raise RuntimeError('BIOMETRIC_ENCRYPTION_KEY environment variable is not set')
    
    if not isinstance(key_env, str):
        raise RuntimeError('BIOMETRIC_ENCRYPTION_KEY must be a string')
    
    if not key_env.strip():
        raise RuntimeError('BIOMETRIC_ENCRYPTION_KEY cannot be empty')
    
    try:
        key_bytes = base64.b64decode(key_env.strip().encode('utf-8'))
        return key_bytes
    except Exception as e:
        raise RuntimeError(f'Invalid Base64 encoding in BIOMETRIC_ENCRYPTION_KEY: {e}')


def validate_key(key: bytes) -> None:
    """
    Validate encryption key strength and format.
    
    Args:
        key: Encryption key to validate
    
    Raises:
        ValueError: If key is invalid
    """
    if not isinstance(key, bytes):
        raise ValueError('Key must be bytes')
    
    if not key:
        raise ValueError('Key cannot be empty')
    
    valid_lengths = {16, 24, 32}  # AES-128, AES-192, AES-256
    key_length = len(key)
    
    if key_length not in valid_lengths:
        raise ValueError(
            f'Invalid key length: {key_length} bytes. '
            f'Must be one of: {sorted(valid_lengths)} bytes'
        )


def get_encryption_key() -> bytes:
    """
    Get validated encryption key.
    
    Returns:
        Validated encryption key as bytes
    
    Raises:
        RuntimeError: If key loading fails
        ValueError: If key validation fails
    """
    key = load_encryption_key()
    validate_key(key)
    return key


def is_key_available() -> bool:
    """
    Check if encryption key is available and valid.
    
    Returns:
        True if key is available and valid, False otherwise
    """
    try:
        get_encryption_key()
        return True
    except (RuntimeError, ValueError):
        return False


def get_key_info() -> dict:
    """
    Get information about the encryption key.
    
    Returns:
        Dictionary with key information (without exposing the key itself)
    """
    try:
        key = get_encryption_key()
        return {
            'available': True,
            'length_bytes': len(key),
            'strength': {
                16: 'AES-128',
                24: 'AES-192', 
                32: 'AES-256'
            }.get(len(key), 'Unknown'),
            'encoded_length': len(base64.b64encode(key))
        }
    except (RuntimeError, ValueError) as e:
        return {
            'available': False,
            'error': str(e),
            'length_bytes': 0,
            'strength': 'None',
            'encoded_length': 0
        }
