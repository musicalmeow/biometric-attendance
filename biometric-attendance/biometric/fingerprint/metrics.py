from typing import List, Tuple
import math


def validate_scores(scores: List[float]) -> None:
    """Validate score list format and values."""
    if not isinstance(scores, list):
        raise ValueError("Scores must be a list")
    
    if not scores:
        raise ValueError("Scores list cannot be empty")
    
    for i, score in enumerate(scores):
        if not isinstance(score, (int, float)):
            raise ValueError(f"Score at index {i} must be numeric")
        if not math.isfinite(score):
            raise ValueError(f"Score at index {i} must be finite")
        if score < 0.0 or score > 1.0:
            raise ValueError(f"Score at index {i} must be between 0.0 and 1.0")


def validate_threshold(threshold: float) -> None:
    """Validate threshold value."""
    if not isinstance(threshold, (int, float)):
        raise ValueError("Threshold must be numeric")
    if not math.isfinite(threshold):
        raise ValueError("Threshold must be finite")
    if threshold < 0.0 or threshold > 1.0:
        raise ValueError("Threshold must be between 0.0 and 1.0")


def false_acceptance_rate(scores: List[float], threshold: float) -> float:
    """
    Calculate False Acceptance Rate (FAR).
    
    FAR = (Number of impostor scores >= threshold) / (Total impostor scores)
    
    Args:
        scores: List of impostor matching scores
        threshold: Decision threshold
    
    Returns:
        False acceptance rate between 0.0 and 1.0
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_scores(scores)
    validate_threshold(threshold)
    
    false_acceptances = sum(1 for score in scores if score >= threshold)
    far = false_acceptances / len(scores)
    
    return far


def false_rejection_rate(scores: List[float], threshold: float) -> float:
    """
    Calculate False Rejection Rate (FRR).
    
    FRR = (Number of genuine scores < threshold) / (Total genuine scores)
    
    Args:
        scores: List of genuine matching scores
        threshold: Decision threshold
    
    Returns:
        False rejection rate between 0.0 and 1.0
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_scores(scores)
    validate_threshold(threshold)
    
    false_rejections = sum(1 for score in scores if score < threshold)
    frr = false_rejections / len(scores)
    
    return frr


def calculate_far_frr_curve(
    genuine_scores: List[float],
    impostor_scores: List[float]
) -> Tuple[List[float], List[float], List[float]]:
    """
    Calculate FAR and FRR across threshold range.
    
    Args:
        genuine_scores: List of genuine matching scores
        impostor_scores: List of impostor matching scores
    
    Returns:
        Tuple of (thresholds, FAR values, FRR values)
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_scores(genuine_scores)
    validate_scores(impostor_scores)
    
    thresholds = [i / 100.0 for i in range(0, 101)]
    far_values = []
    frr_values = []
    
    for threshold in thresholds:
        far = false_acceptance_rate(impostor_scores, threshold)
        frr = false_rejection_rate(genuine_scores, threshold)
        far_values.append(far)
        frr_values.append(frr)
    
    return thresholds, far_values, frr_values


def equal_error_rate(genuine_scores: List[float], impostor_scores: List[float]) -> float:
    """
    Calculate Equal Error Rate (EER).
    
    EER is the rate at which FAR equals FRR.
    
    Args:
        genuine_scores: List of genuine matching scores
        impostor_scores: List of impostor matching scores
    
    Returns:
        Equal error rate between 0.0 and 1.0
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_scores(genuine_scores)
    validate_scores(impostor_scores)
    
    thresholds, far_values, frr_values = calculate_far_frr_curve(
        genuine_scores, impostor_scores
    )
    
    min_diff = float('inf')
    eer = 0.0
    
    for i, (far, frr) in enumerate(zip(far_values, frr_values)):
        diff = abs(far - frr)
        if diff < min_diff:
            min_diff = diff
            eer = (far + frr) / 2.0
    
    return eer


def detection_error_tradeoff(
    genuine_scores: List[float],
    impostor_scores: List[float]
) -> Tuple[List[float], List[float]]:
    """
    Calculate Detection Error Tradeoff (DET) curve points.
    
    Args:
        genuine_scores: List of genuine matching scores
        impostor_scores: List of impostor matching scores
    
    Returns:
        Tuple of (FAR values, FRR values) for DET curve
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_scores(genuine_scores)
    validate_scores(impostor_scores)
    
    thresholds, far_values, frr_values = calculate_far_frr_curve(
        genuine_scores, impostor_scores
    )
    
    return far_values, frr_values


def recognition_rate(scores: List[float], threshold: float) -> float:
    """
    Calculate recognition rate (1 - FRR).
    
    Args:
        scores: List of genuine matching scores
        threshold: Decision threshold
    
    Returns:
        Recognition rate between 0.0 and 1.0
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_scores(scores)
    validate_threshold(threshold)
    
    frr = false_rejection_rate(scores, threshold)
    return 1.0 - frr


def accuracy_at_threshold(
    genuine_scores: List[float],
    impostor_scores: List[float],
    threshold: float
) -> float:
    """
    Calculate overall accuracy at given threshold.
    
    Args:
        genuine_scores: List of genuine matching scores
        impostor_scores: List of impostor matching scores
        threshold: Decision threshold
    
    Returns:
        Accuracy between 0.0 and 1.0
    
    Raises:
        ValueError: If inputs are invalid
    """
    validate_scores(genuine_scores)
    validate_scores(impostor_scores)
    validate_threshold(threshold)
    
    correct_genuine = sum(1 for score in genuine_scores if score >= threshold)
    correct_impostor = sum(1 for score in impostor_scores if score < threshold)
    
    total_correct = correct_genuine + correct_impostor
    total_samples = len(genuine_scores) + len(impostor_scores)
    
    return total_correct / total_samples
