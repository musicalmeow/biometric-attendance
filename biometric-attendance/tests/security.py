import pytest
import os
from unittest.mock import patch
from security.hashing import hash_password, verify_password
from security.encryption_service import encrypt_data, decrypt_data
from security.token_service import generate_token, verify_token, TokenExpiredError, TokenInvalidError
from audit.integrity_chain import IntegrityChain


class TestPasswordHashing:
    """Unit tests for password hashing utilities."""
    
    def test_same_password_same_hash(self):
        """Test same password produces same hash."""
        password = "test_password_123"
        
        hash1 = hash_password(password)
        hash2 = hash_password(password)
        
        assert hash1 == hash2
        assert hash1.startswith('$2b$')  # bcrypt hash format
    
    def test_different_passwords_different_hashes(self):
        """Test different passwords produce different hashes."""
        password1 = "password1"
        password2 = "password2"
        
        hash1 = hash_password(password1)
        hash2 = hash_password(password2)
        
        assert hash1 != hash2
    
    def test_verify_correct_password(self):
        """Test correct password verification."""
        password = "test_password"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_incorrect_password(self):
        """Test incorrect password verification."""
        password = "correct_password"
        wrong_password = "wrong_password"
        hashed = hash_password(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_empty_password_raises_error(self):
        """Test empty password raises ValueError."""
        with pytest.raises(ValueError, match="Password cannot be empty"):
            hash_password("")
    
    def test_whitespace_password_raises_error(self):
        """Test whitespace-only password raises ValueError."""
        with pytest.raises(ValueError, match="cannot be whitespace only"):
            hash_password("   ")
    
    def test_non_string_password_raises_error(self):
        """Test non-string password raises ValueError."""
        with pytest.raises(ValueError, match="must be a string"):
            hash_password(123)
    
    def test_verify_with_invalid_hash_type(self):
        """Test verification with invalid hash type raises ValueError."""
        password = "test_password"
        
        with pytest.raises(ValueError, match="must be a string"):
            verify_password(password, 123)
    
    def test_verify_with_empty_hash_raises_error(self):
        """Test verification with empty hash raises ValueError."""
        password = "test_password"
        
        with pytest.raises(ValueError, match="cannot be empty"):
            verify_password(password, "")


class TestEncryptionService:
    """Unit tests for encryption/decryption utilities."""
    
    @patch.dict(os.environ, {'ENCRYPTION_KEY': 'dGVzdGtleVlfGVuY3J5cHRpb25rZXk='})
    def test_encrypt_decrypt_round_trip(self, mock_env):
        """Test encryption and decryption round trip."""
        plain_text = "sensitive_biometric_data"
        
        # Encrypt
        encrypted = encrypt_data(plain_text)
        
        assert isinstance(encrypted, str)
        assert encrypted != plain_text
        
        # Decrypt
        decrypted = decrypt_data(encrypted)
        
        assert decrypted == plain_text
    
    @patch.dict(os.environ, {'ENCRYPTION_KEY': 'dGVzdGtleVlfGVuY3J5cHRpb25rZXk='})
    def test_different_inputs_different_encrypted(self, mock_env):
        """Test different inputs produce different encrypted outputs."""
        text1 = "data1"
        text2 = "data2"
        
        encrypted1 = encrypt_data(text1)
        encrypted2 = encrypt_data(text2)
        
        assert encrypted1 != encrypted2
        assert encrypted1 != text1
        assert encrypted2 != text2
    
    @patch.dict(os.environ, {'ENCRYPTION_KEY': 'dGVzdGtleVlfGVuY3J5cHRpb25rZXk='})
    def test_empty_text_encryption(self, mock_env):
        """Test empty text encryption."""
        plain_text = ""
        
        with pytest.raises(ValueError, match="cannot be empty"):
            encrypt_data(plain_text)
    
    @patch.dict(os.environ, {'ENCRYPTION_KEY': 'dGVzdGtleVlfGVuY3J5cHRpb25rZXk='})
    def test_invalid_text_type_encryption(self, mock_env):
        """Test non-string text raises ValueError."""
        with pytest.raises(ValueError, match="must be a string"):
            encrypt_data(123)
    
    @patch.dict(os.environ, {'ENCRYPTION_KEY': 'dGVzdGtleVlfGVuY3J5cHRpb25rZXk='})
    def test_empty_cipher_decryption(self, mock_env):
        """Test empty cipher text decryption."""
        with pytest.raises(ValueError, match="cannot be empty"):
            decrypt_data("")
    
    @patch.dict(os.environ, {'ENCRYPTION_KEY': 'dGVzdGtleVlfGVuY3J5cHRpb25rZXk='})
    def test_invalid_cipher_type_decryption(self, mock_env):
        """Test non-string cipher raises ValueError."""
        with pytest.raises(ValueError, match="must be a string"):
            decrypt_data(123)
    
    @patch.dict(os.environ, {}, clear=True)
    def test_missing_key_raises_runtime_error(self):
        """Test missing encryption key raises RuntimeError."""
        with pytest.raises(RuntimeError, match="ENCRYPTION_KEY environment variable is not set"):
            encrypt_data("test_data")


class TestTokenService:
    """Unit tests for JWT token service."""
    
    @patch.dict(os.environ, {'JWT_SECRET_KEY': 'test_secret_key_for_testing'})
    def test_token_generation_and_verification(self, mock_env):
        """Test token generation and successful verification."""
        user_id = "user_123"
        role = "USER"
        
        # Generate token
        token = generate_token(user_id, role)
        
        assert isinstance(token, str)
        assert len(token) > 0
        
        # Verify token
        payload = verify_token(token)
        
        assert payload['sub'] == user_id
        assert payload['role'] == role
        assert 'iat' in payload
        assert 'exp' in payload
    
    @patch.dict(os.environ, {'JWT_SECRET_KEY': 'test_secret_key_for_testing'})
    def test_different_users_different_tokens(self, mock_env):
        """Test different users produce different tokens."""
        token1 = generate_token("user1", "USER")
        token2 = generate_token("user2", "USER")
        
        assert token1 != token2
        
        # Verify both tokens
        payload1 = verify_token(token1)
        payload2 = verify_token(token2)
        
        assert payload1['sub'] != payload2['sub']
    
    @patch.dict(os.environ, {'JWT_SECRET_KEY': 'test_secret_key_for_testing'})
    def test_invalid_user_id_raises_error(self, mock_env):
        """Test invalid user ID raises ValueError."""
        with pytest.raises(ValueError, match="must be a non-empty string"):
            generate_token("", "USER")
        
        with pytest.raises(ValueError, match="must be a non-empty string"):
            generate_token(123, "USER")
    
    @patch.dict(os.environ, {'JWT_SECRET_KEY': 'test_secret_key_for_testing'})
    def test_invalid_role_raises_error(self, mock_env):
        """Test invalid role raises ValueError."""
        with pytest.raises(ValueError, match="must be a non-empty string"):
            generate_token("user123", "")
        
        with pytest.raises(ValueError, match="must be a non-empty string"):
            generate_token("user123", 123)
    
    @patch.dict(os.environ, {'JWT_SECRET_KEY': 'test_secret_key_for_testing'})
    def test_invalid_token_raises_error(self, mock_env):
        """Test invalid token raises TokenInvalidError."""
        with pytest.raises(TokenInvalidError):
            verify_token("invalid.token.here")
    
    @patch.dict(os.environ, {'JWT_SECRET_KEY': 'test_secret_key_for_testing'})
    def test_empty_token_raises_error(self, mock_env):
        """Test empty token raises TokenInvalidError."""
        with pytest.raises(TokenInvalidError):
            verify_token("")
    
    @patch.dict(os.environ, {'JWT_SECRET_KEY': 'test_secret_key_for_testing'})
    def test_non_string_token_raises_error(self, mock_env):
        """Test non-string token raises TokenInvalidError."""
        with pytest.raises(TokenInvalidError):
            verify_token(123)
    
    @patch.dict(os.environ, {}, clear=True)
    def test_missing_secret_key_raises_runtime_error(self, mock_env):
        """Test missing secret key raises RuntimeError."""
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY environment variable is not set"):
            generate_token("user123", "USER")
    
    @patch.dict(os.environ, {}, clear=True)
    def test_verify_missing_secret_key_raises_runtime_error(self, mock_env):
        """Test verification with missing secret key raises RuntimeError."""
        with pytest.raises(RuntimeError, match="JWT_SECRET_KEY environment variable is not set"):
            verify_token("some.token")


class TestIntegrityChain:
    """Unit tests for audit integrity chain."""
    
    def test_generate_hash_consistency(self):
        """Test hash generation is consistent."""
        previous_hash = "abc123"
        log_data = {"action": "LOGIN", "user": "user1"}
        
        hash1 = IntegrityChain.generate_hash(previous_hash, log_data)
        hash2 = IntegrityChain.generate_hash(previous_hash, log_data)
        
        assert hash1 == hash2
        assert isinstance(hash1, str)
        assert len(hash1) == 64  # SHA-256 hex length
    
    def test_different_inputs_different_hashes(self):
        """Test different inputs produce different hashes."""
        previous_hash = "abc123"
        log_data1 = {"action": "LOGIN"}
        log_data2 = {"action": "LOGOUT"}
        
        hash1 = IntegrityChain.generate_hash(previous_hash, log_data1)
        hash2 = IntegrityChain.generate_hash(previous_hash, log_data2)
        
        assert hash1 != hash2
    
    def test_create_log_entry_with_hash(self):
        """Test log entry creation includes integrity hash."""
        log_data = {"action": "LOGIN", "user": "user1"}
        previous_hash = "prev_hash_123"
        
        log_entry = IntegrityChain.create_log_entry(log_data, previous_hash)
        
        assert 'integrity_hash' in log_entry
        assert log_entry['integrity_hash'] is not None
        assert log_entry['action'] == "LOGIN"
        assert log_entry['user'] == "user1"
    
    def test_extract_log_data_removes_hash(self):
        """Test log data extraction removes integrity hash."""
        log_data = {"action": "LOGIN", "user": "user1"}
        previous_hash = "prev_hash_123"
        
        log_entry = IntegrityChain.create_log_entry(log_data, previous_hash)
        extracted_data = IntegrityChain.extract_log_data(log_entry)
        
        assert 'integrity_hash' not in extracted_data
        assert extracted_data['action'] == "LOGIN"
        assert extracted_data['user'] == "user1"
    
    def test_verify_valid_chain(self):
        """Test verification of valid integrity chain."""
        logs = [
            {"action": "LOGIN", "user": "user1"},
            {"action": "ATTENDANCE", "user": "user1"},
            {"action": "LOGOUT", "user": "user1"}
        ]
        
        # Add integrity hashes
        chain_logs = []
        for i, log in enumerate(logs):
            previous_hash = chain_logs[i-1]['integrity_hash'] if i > 0 else ""
            chain_logs.append(IntegrityChain.create_log_entry(log, previous_hash))
        
        assert IntegrityChain.verify_chain(chain_logs) is True
    
    def test_verify_tampered_chain(self):
        """Test verification detects tampered chain."""
        logs = [
            {"action": "LOGIN", "user": "user1"},
            {"action": "ATTENDANCE", "user": "user1"},
            {"action": "LOGOUT", "user": "user1"}
        ]
        
        # Create chain with correct hashes
        chain_logs = []
        for i, log in enumerate(logs):
            previous_hash = chain_logs[i-1]['integrity_hash'] if i > 0 else ""
            chain_logs.append(IntegrityChain.create_log_entry(log, previous_hash))
        
        # Tamper with middle log
        chain_logs[1]['action'] = "TAMPERED"
        
        assert IntegrityChain.verify_chain(chain_logs) is False
    
    def test_empty_chain_verification(self):
        """Test verification of empty chain."""
        assert IntegrityChain.verify_chain([]) is True
    
    def test_chain_summary(self):
        """Test chain summary generation."""
        logs = [
            {"action": "LOGIN", "user": "user1"},
            {"action": "ATTENDANCE", "user": "user1"}
        ]
        
        # Create chain
        chain_logs = []
        for i, log in enumerate(logs):
            previous_hash = chain_logs[i-1]['integrity_hash'] if i > 0 else ""
            chain_logs.append(IntegrityChain.create_log_entry(log, previous_hash))
        
        summary = IntegrityChain.get_chain_summary(chain_logs)
        
        assert summary['total_logs'] == 2
        assert summary['valid_chain'] is True
        assert 'first_log_hash' in summary
        assert 'last_log_hash' in summary
