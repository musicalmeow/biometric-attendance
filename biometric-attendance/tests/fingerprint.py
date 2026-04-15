import pytest
from biometric.fingerprint.matcher import (
    match_fingerprints,
    FingerprintTemplate,
    validate_template
)


class TestFingerprintMatcher:
    """Unit tests for fingerprint matching logic."""
    
    def test_perfect_match_high_confidence(self):
        """Test perfect fingerprint match returns high confidence."""
        template1 = [0.1, 0.2, 0.3, 0.4, 0.5]
        template2 = [0.1, 0.2, 0.3, 0.4, 0.5]
        
        confidence = match_fingerprints(template1, template2)
        
        assert confidence == 1.0
        assert 0.0 <= confidence <= 1.0
    
    def test_no_match_low_confidence(self):
        """Test completely different fingerprints return low confidence."""
        template1 = [0.1, 0.2, 0.3, 0.4, 0.5]
        template2 = [0.9, 0.8, 0.7, 0.6, 0.5]
        
        confidence = match_fingerprints(template1, template2)
        
        assert confidence < 0.5
        assert 0.0 <= confidence <= 1.0
    
    def test_partial_match_medium_confidence(self):
        """Test partially similar fingerprints return medium confidence."""
        template1 = [0.1, 0.2, 0.3, 0.4, 0.5]
        template2 = [0.1, 0.2, 0.4, 0.4, 0.5]
        
        confidence = match_fingerprints(template1, template2)
        
        assert 0.5 <= confidence <= 0.9
        assert 0.0 <= confidence <= 1.0
    
    def test_empty_template_raises_error(self):
        """Test empty template raises ValueError."""
        template1 = []
        template2 = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="Template cannot be empty"):
            match_fingerprints(template1, template2)
    
    def test_invalid_template_type_raises_error(self):
        """Test non-list template raises ValueError."""
        template1 = "invalid"
        template2 = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="Template must be a list"):
            match_fingerprints(template1, template2)
    
    def test_none_template_raises_error(self):
        """Test None template raises ValueError."""
        template1 = None
        template2 = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="Template must be a list"):
            match_fingerprints(template1, template2)
    
    def test_infinite_value_raises_error(self):
        """Test template with infinite value raises ValueError."""
        template1 = [0.1, float('inf'), 0.3]
        template2 = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="must be finite"):
            match_fingerprints(template1, template2)
    
    def test_nan_value_raises_error(self):
        """Test template with NaN value raises ValueError."""
        template1 = [0.1, float('nan'), 0.3]
        template2 = [0.1, 0.2, 0.3]
        
        with pytest.raises(ValueError, match="must be finite"):
            match_fingerprints(template1, template2)
    
    def test_mismatched_length_raises_error(self):
        """Test templates with different lengths raise ValueError."""
        template1 = [0.1, 0.2, 0.3]
        template2 = [0.1, 0.2, 0.3, 0.4]
        
        with pytest.raises(ValueError, match="Template length mismatch"):
            match_fingerprints(template1, template2)
    
    def test_confidence_score_bounds(self):
        """Test confidence score is always within 0.0-1.0 range."""
        template1 = [0.1, 0.2, 0.3, 0.4, 0.5]
        template2 = [0.9, 0.8, 0.7, 0.6, 0.5]
        
        confidence = match_fingerprints(template1, template2)
        
        assert 0.0 <= confidence <= 1.0
    
    def test_deterministic_behavior(self):
        """Test matching is deterministic (same inputs = same output)."""
        template1 = [0.1, 0.2, 0.3, 0.4, 0.5]
        template2 = [0.1, 0.2, 0.4, 0.4, 0.5]
        
        confidence1 = match_fingerprints(template1, template2)
        confidence2 = match_fingerprints(template1, template2)
        
        assert confidence1 == confidence2
    
    def test_zero_vectors_confidence(self):
        """Test matching zero vectors."""
        template1 = [0.0, 0.0, 0.0]
        template2 = [0.0, 0.0, 0.0]
        
        confidence = match_fingerprints(template1, template2)
        
        # Zero vectors should have some confidence due to Euclidean similarity
        assert 0.0 <= confidence <= 1.0
    
    def test_single_element_templates(self):
        """Test matching single-element templates."""
        template1 = [0.5]
        template2 = [0.5]
        
        confidence = match_fingerprints(template1, template2)
        
        assert confidence == 1.0
        assert 0.0 <= confidence <= 1.0
    
    def test_large_dimensional_templates(self):
        """Test matching high-dimensional templates."""
        template1 = [0.1] * 1000
        template2 = [0.1] * 1000
        
        confidence = match_fingerprints(template1, template2)
        
        assert confidence == 1.0
        assert 0.0 <= confidence <= 1.0


class TestFingerprintTemplateValidation:
    """Unit tests for fingerprint template validation."""
    
    def test_valid_template_passes_validation(self):
        """Test valid template passes validation."""
        template = [0.1, 0.2, 0.3, 0.4, 0.5]
        
        # Should not raise any exception
        validate_template(template)
    
    def test_empty_template_fails_validation(self):
        """Test empty template fails validation."""
        template = []
        
        with pytest.raises(ValueError, match="Template cannot be empty"):
            validate_template(template)
    
    def test_non_list_template_fails_validation(self):
        """Test non-list template fails validation."""
        template = "not_a_list"
        
        with pytest.raises(ValueError, match="Template must be a list"):
            validate_template(template)
    
    def test_none_template_fails_validation(self):
        """Test None template fails validation."""
        template = None
        
        with pytest.raises(ValueError, match="Template must be a list"):
            validate_template(template)
    
    def test_string_element_fails_validation(self):
        """Test template with string elements fails validation."""
        template = [0.1, "invalid", 0.3]
        
        with pytest.raises(ValueError, match="must be numeric"):
            validate_template(template)
    
    def test_infinite_element_fails_validation(self):
        """Test template with infinite element fails validation."""
        template = [0.1, float('inf'), 0.3]
        
        with pytest.raises(ValueError, match="must be finite"):
            validate_template(template)
    
    def test_nan_element_fails_validation(self):
        """Test template with NaN element fails validation."""
        template = [0.1, float('nan'), 0.3]
        
        with pytest.raises(ValueError, match="must be finite"):
            validate_template(template)
