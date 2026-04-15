from typing import List
import math


FingerprintTemplate = List[float]


def validate_template(template: FingerprintTemplate) -> None:
    """Validate fingerprint template format and content."""
    if not isinstance(template, list):
        raise ValueError("Template must be a list")
    
    if not template:
        raise ValueError("Template cannot be empty")
    
    for i, value in enumerate(template):
        if not isinstance(value, (int, float)):
            raise ValueError(f"Template element at index {i} must be numeric")
        if not math.isfinite(value):
            raise ValueError(f"Template element at index {i} must be finite")


def calculate_cosine_similarity(
    template1: FingerprintTemplate,
    template2: FingerprintTemplate
) -> float:
    """Calculate cosine similarity between two templates."""
    dot_product = sum(a * b for a, b in zip(template1, template2))
    
    magnitude1 = math.sqrt(sum(a * a for a in template1))
    magnitude2 = math.sqrt(sum(b * b for b in template2))
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    
    return dot_product / (magnitude1 * magnitude2)


def calculate_euclidean_similarity(
    template1: FingerprintTemplate,
    template2: FingerprintTemplate
) -> float:
    """Calculate normalized Euclidean similarity between two templates."""
    euclidean_distance = math.sqrt(
        sum((a - b) ** 2 for a, b in zip(template1, template2))
    )
    
    max_possible_distance = math.sqrt(
        sum(max(a, b) ** 2 for a, b in zip(template1, template2))
    )
    
    if max_possible_distance == 0:
        return 1.0
    
    similarity = 1.0 - (euclidean_distance / max_possible_distance)
    return max(0.0, similarity)


def match_fingerprints(
    stored_template: FingerprintTemplate,
    input_template: FingerprintTemplate
) -> float:
    """
    Match fingerprint templates and return confidence score.
    
    Args:
        stored_template: Stored fingerprint template
        input_template: Input fingerprint template to match
    
    Returns:
        Confidence score between 0.0 and 1.0
    
    Raises:
        ValueError: If templates are invalid
    """
    validate_template(stored_template)
    validate_template(input_template)
    
    if len(stored_template) != len(input_template):
        raise ValueError(
            f"Template length mismatch: stored={len(stored_template)}, "
            f"input={len(input_template)}"
        )
    
    cosine_sim = calculate_cosine_similarity(stored_template, input_template)
    euclidean_sim = calculate_euclidean_similarity(stored_template, input_template)
    
    confidence_score = (cosine_sim + euclidean_sim) / 2.0
    
    return max(0.0, min(1.0, confidence_score))