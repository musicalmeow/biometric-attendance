from typing import List
import math


FaceEmbedding = List[float]


def validate_embedding(embedding: FaceEmbedding) -> None:
    """Validate face embedding format and content."""
    if not isinstance(embedding, list):
        raise ValueError("Embedding must be a list")
    
    if not embedding:
        raise ValueError("Embedding cannot be empty")
    
    for i, value in enumerate(embedding):
        if not isinstance(value, (int, float)):
            raise ValueError(f"Embedding element at index {i} must be numeric")
        if not math.isfinite(value):
            raise ValueError(f"Embedding element at index {i} must be finite")


def calculate_cosine_similarity(
    embedding1: FaceEmbedding,
    embedding2: FaceEmbedding
) -> float:
    """Calculate cosine similarity between two embeddings."""
    dot_product = sum(a * b for a, b in zip(embedding1, embedding2))
    
    magnitude1 = math.sqrt(sum(a * a for a in embedding1))
    magnitude2 = math.sqrt(sum(b * b for b in embedding2))
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    
    return dot_product / (magnitude1 * magnitude2)


def calculate_euclidean_similarity(
    embedding1: FaceEmbedding,
    embedding2: FaceEmbedding
) -> float:
    """Calculate normalized Euclidean similarity between two embeddings."""
    euclidean_distance = math.sqrt(
        sum((a - b) ** 2 for a, b in zip(embedding1, embedding2))
    )
    
    max_possible_distance = math.sqrt(
        sum(max(a, b) ** 2 for a, b in zip(embedding1, embedding2))
    )
    
    if max_possible_distance == 0:
        return 1.0
    
    similarity = 1.0 - (euclidean_distance / max_possible_distance)
    return max(0.0, similarity)


def match_faces(
    stored_embedding: FaceEmbedding,
    input_embedding: FaceEmbedding
) -> float:
    """
    Match face embeddings and return confidence score.
    
    Args:
        stored_embedding: Stored face embedding
        input_embedding: Input face embedding to match
    
    Returns:
        Confidence score between 0.0 and 1.0
    
    Raises:
        ValueError: If embeddings are invalid
    """
    validate_embedding(stored_embedding)
    validate_embedding(input_embedding)
    
    if len(stored_embedding) != len(input_embedding):
        raise ValueError(
            f"Embedding length mismatch: stored={len(stored_embedding)}, "
            f"input={len(input_embedding)}"
        )
    
    cosine_sim = calculate_cosine_similarity(stored_embedding, input_embedding)
    euclidean_sim = calculate_euclidean_similarity(stored_embedding, input_embedding)
    
    confidence_score = (cosine_sim + euclidean_sim) / 2.0
    
    return max(0.0, min(1.0, confidence_score))
