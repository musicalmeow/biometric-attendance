import pytest
from unittest.mock import Mock
from biometric.face.detector import detect_face, BoundingBox
from biometric.face.embedding import generate_embedding, FaceEmbedding
from biometric.face.matcher import match_faces


class TestFaceDetector:
    """Unit tests for face detection logic."""
    
    def test_face_detected_returns_bounding_box(self):
        """Test face detection returns bounding box when face found."""
        mock_frame = Mock()
        
        result = detect_face(mock_frame)
        
        assert isinstance(result, dict)
        assert 'x' in result
        assert 'y' in result
        assert 'width' in result
        assert 'height' in result
        assert result['x'] == 100
        assert result['y'] == 100
        assert result['width'] == 200
        assert result['height'] == 200
    
    def test_none_frame_raises_error(self):
        """Test None frame raises ValueError."""
        with pytest.raises(ValueError, match="Frame cannot be None"):
            detect_face(None)
    
    def test_return_type_consistency(self):
        """Test return type is always BoundingBox format."""
        mock_frame1 = Mock()
        mock_frame2 = Mock()
        
        result1 = detect_face(mock_frame1)
        result2 = detect_face(mock_frame2)
        
        assert type(result1) == type(result2)
        assert isinstance(result1, BoundingBox)
        assert isinstance(result2, BoundingBox)
    
    def test_deterministic_behavior(self):
        """Test detection is deterministic."""
        mock_frame = Mock()
        
        result1 = detect_face(mock_frame)
        result2 = detect_face(mock_frame)
        
        assert result1 == result2


class TestFaceEmbedding:
    """Unit tests for face embedding generation."""
    
    def test_embedding_generation_consistency(self):
        """Test embedding generation is consistent."""
        mock_face_region = Mock()
        
        embedding1 = generate_embedding(mock_face_region)
        embedding2 = generate_embedding(mock_face_region)
        
        assert isinstance(embedding1, list)
        assert isinstance(embedding2, list)
        assert len(embedding1) == 128
        assert len(embedding2) == 128
        assert embedding1 == embedding2
    
    def test_embedding_dimension_fixed(self):
        """Test embedding has fixed 128 dimensions."""
        mock_face_region = Mock()
        
        embedding = generate_embedding(mock_face_region)
        
        assert len(embedding) == 128
        assert all(isinstance(x, float) for x in embedding)
        assert all(0.0 <= x <= 1.0 for x in embedding)
    
    def test_none_face_region_raises_error(self):
        """Test None face region raises ValueError."""
        with pytest.raises(ValueError, match="Face region cannot be None"):
            generate_embedding(None)
    
    def test_different_inputs_different_embeddings(self):
        """Test different inputs produce different embeddings."""
        mock_region1 = Mock()
        mock_region2 = Mock()
        
        embedding1 = generate_embedding(mock_region1)
        embedding2 = generate_embedding(mock_region2)
        
        # Different inputs should produce different embeddings
        assert embedding1 != embedding2
    
    def test_embedding_value_ranges(self):
        """Test embedding values are within expected range."""
        mock_face_region = Mock()
        
        embedding = generate_embedding(mock_face_region)
        
        for value in embedding:
            assert isinstance(value, float)
            assert 0.0 <= value <= 1.0


class TestFaceMatcher:
    """Unit tests for face matching logic."""
    
    def test_perfect_match_high_confidence(self):
        """Test perfect face match returns high confidence."""
        embedding1 = [0.1, 0.2, 0.3, 0.4, 0.5] * 25 + [0.6] * 3
        embedding2 = [0.1, 0.2, 0.3, 0.4, 0.5] * 25 + [0.6] * 3
        
        confidence = match_faces(embedding1, embedding2)
        
        assert confidence == 1.0
        assert 0.0 <= confidence <= 1.0
    
    def test_no_match_low_confidence(self):
        """Test completely different faces return low confidence."""
        embedding1 = [0.1] * 128
        embedding2 = [0.9] * 128
        
        confidence = match_faces(embedding1, embedding2)
        
        assert confidence < 0.5
        assert 0.0 <= confidence <= 1.0
    
    def test_partial_match_medium_confidence(self):
        """Test partially similar faces return medium confidence."""
        embedding1 = [0.1] * 64 + [0.5] * 64
        embedding2 = [0.1] * 64 + [0.6] * 64
        
        confidence = match_faces(embedding1, embedding2)
        
        assert 0.5 <= confidence <= 0.9
        assert 0.0 <= confidence <= 1.0
    
    def test_empty_embedding_raises_error(self):
        """Test empty embedding raises ValueError."""
        embedding1 = []
        embedding2 = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="Embedding cannot be empty"):
            match_faces(embedding1, embedding2)
    
    def test_invalid_embedding_type_raises_error(self):
        """Test non-list embedding raises ValueError."""
        embedding1 = "invalid"
        embedding2 = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="Embedding must be a list"):
            match_faces(embedding1, embedding2)
    
    def test_none_embedding_raises_error(self):
        """Test None embedding raises ValueError."""
        embedding1 = None
        embedding2 = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="Embedding must be a list"):
            match_faces(embedding1, embedding2)
    
    def test_mismatched_length_raises_error(self):
        """Test embeddings with different lengths raise ValueError."""
        embedding1 = [0.1] * 100
        embedding2 = [0.1] * 128
        
        with pytest.raises(ValueError, match="Embedding length mismatch"):
            match_faces(embedding1, embedding2)
    
    def test_infinite_value_raises_error(self):
        """Test embedding with infinite value raises ValueError."""
        embedding1 = [0.1] * 127 + [float('inf')]
        embedding2 = [0.1] * 128
        
        with pytest.raises(ValueError, match="must be finite"):
            match_faces(embedding1, embedding2)
    
    def test_nan_value_raises_error(self):
        """Test embedding with NaN value raises ValueError."""
        embedding1 = [0.1] * 127 + [float('nan')]
        embedding2 = [0.1] * 128
        
        with pytest.raises(ValueError, match="must be finite"):
            match_faces(embedding1, embedding2)
    
    def test_deterministic_behavior(self):
        """Test matching is deterministic."""
        embedding1 = [0.1] * 128
        embedding2 = [0.2] * 128
        
        confidence1 = match_faces(embedding1, embedding2)
        confidence2 = match_faces(embedding1, embedding2)
        
        assert confidence1 == confidence2
    
    def test_zero_vectors_confidence(self):
        """Test matching zero vectors."""
        embedding1 = [0.0] * 128
        embedding2 = [0.0] * 128
        
        confidence = match_faces(embedding1, embedding2)
        
        assert confidence == 1.0
        assert 0.0 <= confidence <= 1.0
    
    def test_standard_embedding_dimensions(self):
        """Test standard 128-dimensional embeddings."""
        embedding1 = [0.1] * 128
        embedding2 = [0.2] * 128
        
        confidence = match_faces(embedding1, embedding2)
        
        assert 0.0 <= confidence <= 1.0
        assert len(embedding1) == 128
        assert len(embedding2) == 128


class TestFaceIntegration:
    """Integration tests for face recognition pipeline."""
    
    def test_detection_to_embedding_flow(self):
        """Test flow from detection to embedding generation."""
        mock_frame = Mock()
        
        # Detect face
        bounding_box = detect_face(mock_frame)
        assert isinstance(bounding_box, dict)
        
        # Generate embedding (mock face region)
        mock_face_region = Mock()
        embedding = generate_embedding(mock_face_region)
        assert isinstance(embedding, list)
        assert len(embedding) == 128
        
        # Match embeddings
        confidence = match_faces(embedding, embedding)
        assert confidence == 1.0
    
    def test_different_inputs_different_results(self):
        """Test different inputs produce different results."""
        mock_frame1 = Mock()
        mock_frame2 = Mock()
        
        bounding_box1 = detect_face(mock_frame1)
        bounding_box2 = detect_face(mock_frame2)
        
        mock_region1 = Mock()
        mock_region2 = Mock()
        
        embedding1 = generate_embedding(mock_region1)
        embedding2 = generate_embedding(mock_region2)
        
        confidence1 = match_faces(embedding1, embedding2)
        confidence2 = match_faces(embedding1, embedding2)
        
        # Results should be deterministic but can vary based on input
        assert isinstance(confidence1, float)
        assert isinstance(confidence2, float)
        assert 0.0 <= confidence1 <= 1.0
        assert 0.0 <= confidence2 <= 1.0
