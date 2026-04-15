from typing import List, Optional
import math


def normalize_score(score: float) -> float:
    """
    Normalize raw similarity score to 0.0-1.0 range.
    
    Args:
        score: Raw similarity score
    
    Returns:
        Normalized score between 0.0 and 1.0
    
    Raises:
        ValueError: If score is NaN or infinite
    """
    if not isinstance(score, (int, float)):
        raise ValueError("Score must be numeric")
    
    if not math.isfinite(score):
        raise ValueError("Score must be finite (not NaN or infinite)")
    
    # Clamp to valid range
    normalized = max(0.0, min(1.0, float(score)))
    
    return normalized


def validate_score(score: float) -> None:
    """
    Validate confidence score is within acceptable range.
    
    Args:
        score: Confidence score to validate
    
    Raises:
        ValueError: If score is outside 0.0-1.0 range or invalid
    """
    if not isinstance(score, (int, float)):
        raise ValueError("Score must be numeric")
    
    if not math.isfinite(score):
        raise ValueError("Score must be finite (not NaN or infinite)")
    
    if score < 0.0 or score > 1.0:
        raise ValueError(f"Score must be between 0.0 and 1.0, got {score}")


def validate_score_list(scores: List[float]) -> None:
    """
    Validate list of confidence scores.
    
    Args:
        scores: List of confidence scores
    
    Raises:
        ValueError: If scores list is invalid
    """
    if not isinstance(scores, list):
        raise ValueError("Scores must be a list")
    
    if not scores:
        raise ValueError("Scores list cannot be empty")
    
    for i, score in enumerate(scores):
        try:
            validate_score(score)
        except ValueError as e:
            raise ValueError(f"Score at index {i}: {e}")


def validate_weights(weights: List[float], score_count: int) -> None:
    """
    Validate weight list for score fusion.
    
    Args:
        weights: List of weights
        score_count: Expected number of scores
    
    Raises:
        ValueError: If weights are invalid
    """
    if not isinstance(weights, list):
        raise ValueError("Weights must be a list")
    
    if len(weights) != score_count:
        raise ValueError(
            f"Weight count {len(weights)} must match score count {score_count}"
        )
    
    for i, weight in enumerate(weights):
        if not isinstance(weight, (int, float)):
            raise ValueError(f"Weight at index {i} must be numeric")
        
        if not math.isfinite(weight):
            raise ValueError(f"Weight at index {i} must be finite")
        
        if weight < 0.0:
            raise ValueError(f"Weight at index {i} cannot be negative")
    
    total_weight = sum(weights)
    if total_weight == 0.0:
        raise ValueError("Sum of weights cannot be zero")


def fuse_scores(
    scores: List[float],
    weights: Optional[List[float]] = None
) -> float:
    """
    Fuse multiple confidence scores into single confidence value.
    
    Args:
        scores: List of confidence scores to fuse
        weights: Optional weights for weighted average
    
    Returns:
        Fused confidence score between 0.0 and 1.0
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_score_list(scores)
    
    # Normalize all scores first
    normalized_scores = [normalize_score(score) for score in scores]
    
    if weights is None:
        # Simple average
        fused_score = sum(normalized_scores) / len(normalized_scores)
    else:
        # Weighted average
        validate_weights(weights, len(normalized_scores))
        
        weighted_sum = sum(score * weight for score, weight in zip(normalized_scores, weights))
        total_weight = sum(weights)
        
        fused_score = weighted_sum / total_weight
    
    # Ensure final result is normalized
    return normalize_score(fused_score)


def weighted_average(scores: List[float], weights: List[float]) -> float:
    """
    Calculate weighted average of scores.
    
    Args:
        scores: List of confidence scores
        weights: List of weights
    
    Returns:
        Weighted average score
    
    Raises:
        ValueError: If inputs are invalid
    """
    return fuse_scores(scores, weights)


def simple_average(scores: List[float]) -> float:
    """
    Calculate simple average of scores.
    
    Args:
        scores: List of confidence scores
    
    Returns:
        Simple average score
    
    Raises:
        ValueError: If inputs are invalid
    """
    return fuse_scores(scores)


def max_score(scores: List[float]) -> float:
    """
    Get maximum score from list.
    
    Args:
        scores: List of confidence scores
    
    Returns:
        Maximum score
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_score_list(scores)
    normalized_scores = [normalize_score(score) for score in scores]
    return max(normalized_scores)


def min_score(scores: List[float]) -> float:
    """
    Get minimum score from list.
    
    Args:
        scores: List of confidence scores
    
    Returns:
        Minimum score
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_score_list(scores)
    normalized_scores = [normalize_score(score) for score in scores]
    return min(normalized_scores)
