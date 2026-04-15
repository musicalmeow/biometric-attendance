from typing import Any, List
import hashlib


FaceRegion = Any
FaceEmbedding = List[float]


def validate_face_region(face_region: FaceRegion) -> None:
    """Validate face region input."""
    if face_region is None:
        raise ValueError("Face region cannot be None")


def hash_to_floats(hash_hex: str, length: int = 128) -> List[float]:
    """Convert hash string to list of normalized floats."""
    # Convert hex hash to bytes
    hash_bytes = bytes.fromhex(hash_hex)
    
    # Generate more bytes if needed for desired length
    while len(hash_bytes) < length:
        hash_bytes += hashlib.sha256(hash_bytes).digest()
    
    # Convert bytes to normalized floats
    floats = []
    for i in range(length):
        byte_val = hash_bytes[i % len(hash_bytes)]
        normalized = byte_val / 255.0
        floats.append(normalized)
    
    return floats


def generate_embedding(face_region: FaceRegion) -> FaceEmbedding:
    """
    Generate deterministic face embedding from face region.
    
    Args:
        face_region: Detected face region abstraction
    
    Returns:
        Fixed-length face embedding vector
    
    Raises:
        ValueError: If face region is invalid
    """
    validate_face_region(face_region)
    
    # Create deterministic hash from face region representation
    # In real implementation, this would use deep learning models
    # For now, use hash-based deterministic generation
    
    # Convert face region to string representation
    region_str = str(face_region)
    
    # Generate SHA-256 hash
    hash_obj = hashlib.sha256(region_str.encode('utf-8'))
    hash_hex = hash_obj.hexdigest()
    
    # Convert hash to 128-dimensional embedding
    embedding = hash_to_floats(hash_hex, 128)
    
    return embedding
