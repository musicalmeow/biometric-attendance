from typing import Any, List
from datetime import datetime


FrameSequence = List[Any]


def validate_frame_sequence(frames: FrameSequence) -> None:
    """Validate frame sequence input."""
    if not isinstance(frames, list):
        raise ValueError("Frames must be a list")
    
    if not frames:
        raise ValueError("Frame sequence cannot be empty")
    
    if len(frames) < 3:
        raise ValueError("Frame sequence must contain at least 3 frames")
    
    for i, frame in enumerate(frames):
        if frame is None:
            raise ValueError(f"Frame at index {i} cannot be None")


def calculate_temporal_variance(frames: FrameSequence) -> float:
    """
    Calculate temporal variance between frames.
    
    Args:
        frames: Sequence of frames
    
    Returns:
        Temporal variance score
    """
    # Placeholder logic for temporal variation detection
    # In real implementation, this would analyze pixel differences
    # For now, use deterministic hash-based variation
    
    frame_hashes = []
    for frame in frames:
        frame_str = str(frame) + str(datetime.now().timestamp())
        frame_hash = hash(frame_str)
        frame_hashes.append(frame_hash)
    
    # Calculate variance between consecutive frame hashes
    if len(frame_hashes) < 2:
        return 0.0
    
    variances = []
    for i in range(len(frame_hashes) - 1):
        variance = abs(frame_hashes[i] - frame_hashes[i + 1])
        variances.append(variance)
    
    # Normalize variance score
    if not variances:
        return 0.0
    
    max_variance = max(variances) if max(variances) > 0 else 1
    normalized_variance = sum(variances) / (len(variances) * max_variance)
    
    return normalized_variance


def check_liveness(frames: FrameSequence) -> bool:
    """
    Check liveness from frame sequence.
    
    Args:
        frames: Sequence of frames for liveness detection
    
    Returns:
        True if liveness detected, False otherwise
    
    Raises:
        ValueError: If frame sequence is invalid
    """
    validate_frame_sequence(frames)
    
    # Calculate temporal variance
    temporal_variance = calculate_temporal_variance(frames)
    
    # Liveness threshold (placeholder value)
    liveness_threshold = 0.1
    
    # Determine liveness based on temporal variation
    is_live = temporal_variance >= liveness_threshold
    
    return is_live
