from typing import Optional
import base64
import os
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend


def get_encryption_key() -> bytes:
    """Get encryption key from environment variable."""
    key = os.environ.get('ENCRYPTION_KEY')
    if not key:
        raise RuntimeError('ENCRYPTION_KEY environment variable is not set')
    
    # Decode base64 key
    try:
        return base64.b64decode(key.encode('utf-8'))
    except Exception as e:
        raise RuntimeError(f'Invalid ENCRYPTION_KEY format: {e}')


def validate_plain_text(plain_text: str) -> None:
    """Validate plain text input."""
    if not isinstance(plain_text, str):
        raise ValueError('Plain text must be a string')
    
    if not plain_text:
        raise ValueError('Plain text cannot be empty')


def validate_cipher_text(cipher_text: str) -> None:
    """Validate cipher text input."""
    if not isinstance(cipher_text, str):
        raise ValueError('Cipher text must be a string')
    
    if not cipher_text:
        raise ValueError('Cipher text cannot be empty')


def encrypt_data(plain_text: str) -> str:
    """
    Encrypt data using AES encryption.
    
    Args:
        plain_text: Plain text to encrypt
    
    Returns:
        Base64-encoded encrypted string
    
    Raises:
        ValueError: If input is invalid
        RuntimeError: If encryption fails
    """
    validate_plain_text(plain_text)
    
    try:
        key = get_encryption_key()
        
        # Generate random IV
        iv = os.urandom(16)
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        
        # Apply padding
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(plain_text.encode('utf-8'))
        padded_data += padder.finalize()
        
        # Encrypt
        encrypted = encryptor.update(padded_data) + encryptor.finalize()
        
        # Combine IV and encrypted data
        combined = iv + encrypted
        
        # Return base64 encoded
        return base64.b64encode(combined).decode('utf-8')
        
    except Exception as e:
        raise RuntimeError(f'Encryption failed: {e}')


def decrypt_data(cipher_text: str) -> str:
    """
    Decrypt AES encrypted data.
    
    Args:
        cipher_text: Base64-encoded encrypted string
    
    Returns:
        Decrypted plain text
    
    Raises:
        ValueError: If input is invalid
        RuntimeError: If decryption fails
    """
    validate_cipher_text(cipher_text)
    
    try:
        key = get_encryption_key()
        
        # Decode base64
        combined = base64.b64decode(cipher_text.encode('utf-8'))
        
        # Extract IV and encrypted data
        iv = combined[:16]
        encrypted = combined[16:]
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        
        # Decrypt
        padded_data = decryptor.update(encrypted) + decryptor.finalize()
        
        # Remove padding
        unpadder = padding.PKCS7(128).unpadder()
        data = unpadder.update(padded_data)
        data += unpadder.finalize()
        
        return data.decode('utf-8')
        
    except Exception as e:
        raise RuntimeError(f'Decryption failed: {e}')


def encrypt_bytes(data: bytes) -> str:
    """
    Encrypt binary data using AES encryption.
    
    Args:
        data: Binary data to encrypt
    
    Returns:
        Base64-encoded encrypted string
    
    Raises:
        ValueError: If input is invalid
        RuntimeError: If encryption fails
    """
    if not isinstance(data, bytes):
        raise ValueError('Data must be bytes')
    
    if not data:
        raise ValueError('Data cannot be empty')
    
    try:
        key = get_encryption_key()
        
        # Generate random IV
        iv = os.urandom(16)
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        encryptor = cipher.encryptor()
        
        # Apply padding
        padder = padding.PKCS7(128).padder()
        padded_data = padder.update(data)
        padded_data += padder.finalize()
        
        # Encrypt
        encrypted = encryptor.update(padded_data) + encryptor.finalize()
        
        # Combine IV and encrypted data
        combined = iv + encrypted
        
        # Return base64 encoded
        return base64.b64encode(combined).decode('utf-8')
        
    except Exception as e:
        raise RuntimeError(f'Encryption failed: {e}')


def decrypt_bytes(cipher_text: str) -> bytes:
    """
    Decrypt AES encrypted data to binary.
    
    Args:
        cipher_text: Base64-encoded encrypted string
    
    Returns:
        Decrypted binary data
    
    Raises:
        ValueError: If input is invalid
        RuntimeError: If decryption fails
    """
    validate_cipher_text(cipher_text)
    
    try:
        key = get_encryption_key()
        
        # Decode base64
        combined = base64.b64decode(cipher_text.encode('utf-8'))
        
        # Extract IV and encrypted data
        iv = combined[:16]
        encrypted = combined[16:]
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(key),
            modes.CBC(iv),
            backend=default_backend()
        )
        decryptor = cipher.decryptor()
        
        # Decrypt
        padded_data = decryptor.update(encrypted) + decryptor.finalize()
        
        # Remove padding
        unpadder = padding.PKCS7(128).unpadder()
        data = unpadder.update(padded_data)
        data += unpadder.finalize()
        
        return data
        
    except Exception as e:
        raise RuntimeError(f'Decryption failed: {e}')
