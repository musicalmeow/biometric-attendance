import bcrypt
from typing import Union


BCRYPT_COST = 12


def validate_password_input(password: str) -> None:
    """Validate password input for security requirements."""
    if not isinstance(password, str):
        raise ValueError("Password must be a string")
    
    if not password:
        raise ValueError("Password cannot be empty")
    
    if len(password.strip()) == 0:
        raise ValueError("Password cannot be whitespace only")


def hash_password(plain_password: str) -> str:
    """
    Hash a plain password using bcrypt with automatic salting.
    
    Args:
        plain_password: Plain text password to hash
    
    Returns:
        Salted bcrypt hash as string
    
    Raises:
        ValueError: If password input is invalid
    """
    validate_password_input(plain_password)
    
    password_bytes = plain_password.encode('utf-8')
    
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt(BCRYPT_COST))
    
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a bcrypt hash.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Stored bcrypt hash to verify against
    
    Returns:
        True if password matches hash, False otherwise
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_password_input(plain_password)
    
    if not isinstance(hashed_password, str):
        raise ValueError("Hashed password must be a string")
    
    if not hashed_password:
        raise ValueError("Hashed password cannot be empty")
    
    try:
        plain_bytes = plain_password.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        
        return bcrypt.checkpw(plain_bytes, hashed_bytes)
    except Exception:
        return False
