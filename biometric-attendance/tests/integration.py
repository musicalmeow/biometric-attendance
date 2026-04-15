import pytest
from unittest.mock import Mock, patch
from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from api.controllers.attendance_controller import process_attendance
from api.controllers.biometric_controller import verify_and_process_biometric
from services.attendance_service import create_attendance_record, save_attendance
from services.decision_engine import BiometricResult, DecisionResult, evaluate_attendance
from services.user_service import User, get_user_by_id
from audit.audit_logger import AuditLogger
from audit.integrity_chain import IntegrityChain
from persistence.repositories.attendance_repo import AttendanceRepository
from persistence.repositories.biometric_repo import BiometricRepository
from persistence.repositories.audit_repo import AuditRepository
from persistence.models.attendance_log import AttendanceLog
from persistence.models.biometric_template import BiometricTemplate
from persistence.models.user import User as UserModel
from persistence.database import Base


@pytest.fixture
def test_db():
    """Create test database session."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()
    yield session
    session.close()


@pytest.fixture
def mock_audit_logger():
    """Create mock audit logger."""
    return Mock(spec=AuditLogger)


@pytest.fixture
def mock_user():
    """Create mock user."""
    return User(
        user_id="test_user_123",
        name="Test User",
        role="USER",
        active=True
    )


@pytest.fixture
def mock_biometric_result():
    """Create mock biometric result."""
    return BiometricResult(
        method="FINGERPRINT",
        confidence_score=0.95,
        device_trust=True,
        timestamp=datetime.now(timezone.utc)
    )


class TestAttendanceFlow:
    """Integration tests for complete attendance marking flow."""
    
    def test_successful_attendance_flow(self, test_db, mock_user, mock_biometric_result):
        """Test complete successful attendance marking flow."""
        # Setup repositories
        attendance_repo = AttendanceRepository()
        biometric_repo = BiometricRepository()
        audit_repo = AuditRepository()
        audit_logger = AuditLogger(audit_repo)
        
        # Create user in database
        user_model = UserModel(
            id=uuid4(),
            name=mock_user.name,
            email="test@example.com",
            role=mock_user.role,
            is_active=mock_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        # Mock biometric template
        biometric_template = BiometricTemplate(
            id=uuid4(),
            user_id=user_model.id,
            modality=mock_biometric_result.method,
            template_hash="mock_template_hash",
            confidence_score=0.95
        )
        test_db.add(biometric_template)
        test_db.flush()
        
        # Process attendance
        result = process_attendance(mock_user.user_id, mock_biometric_result)
        
        # Verify result
        assert result['success'] is True
        assert result['attendance_data'] is not None
        assert result['attendance_data']['user_id'] == mock_user.user_id
        assert result['attendance_data']['status'] == 'PRESENT'
        
        # Verify database record
        attendance_records = test_db.query(AttendanceLog).all()
        assert len(attendance_records) == 1
        assert attendance_records[0].user_id == user_model.id
        assert attendance_records[0].status == 'present'
        assert attendance_records[0].modality_used == mock_biometric_result.method
    
    def test_attendance_flow_with_low_confidence(self, test_db, mock_user):
        """Test attendance flow with low confidence biometric result."""
        # Setup user
        user_model = UserModel(
            id=uuid4(),
            name=mock_user.name,
            email="test@example.com",
            role=mock_user.role,
            is_active=mock_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        # Create low confidence biometric result
        low_confidence_result = BiometricResult(
            method="FINGERPRINT",
            confidence_score=0.3,
            device_trust=True,
            timestamp=datetime.now(timezone.utc)
        )
        
        # Process attendance
        result = process_attendance(mock_user.user_id, low_confidence_result)
        
        # Verify rejection
        assert result['success'] is False
        assert result['attendance_data'] is None
        assert 'rejected' in result['message'].lower()
        
        # Verify no attendance record created
        attendance_records = test_db.query(AttendanceLog).all()
        assert len(attendance_records) == 0
    
    def test_attendance_flow_with_untrusted_device(self, test_db, mock_user):
        """Test attendance flow with untrusted device."""
        # Setup user
        user_model = UserModel(
            id=uuid4(),
            name=mock_user.name,
            email="test@example.com",
            role=mock_user.role,
            is_active=mock_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        # Create untrusted device biometric result
        untrusted_result = BiometricResult(
            method="FINGERPRINT",
            confidence_score=0.95,
            device_trust=False,
            timestamp=datetime.now(timezone.utc)
        )
        
        # Process attendance
        result = process_attendance(mock_user.user_id, untrusted_result)
        
        # Verify rejection
        assert result['success'] is False
        assert result['attendance_data'] is None
        assert 'trust' in result['message'].lower() or 'device' in result['message'].lower()
    
    def test_attendance_flow_with_inactive_user(self, test_db):
        """Test attendance flow with inactive user."""
        # Create inactive user
        inactive_user = User(
            user_id="inactive_user_123",
            name="Inactive User",
            role="USER",
            active=False
        )
        
        user_model = UserModel(
            id=uuid4(),
            name=inactive_user.name,
            email="inactive@example.com",
            role=inactive_user.role,
            is_active=inactive_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        # Create valid biometric result
        biometric_result = BiometricResult(
            method="FINGERPRINT",
            confidence_score=0.95,
            device_trust=True,
            timestamp=datetime.now(timezone.utc)
        )
        
        # Process attendance
        result = process_attendance(inactive_user.user_id, biometric_result)
        
        # Verify rejection due to inactive user
        assert result['success'] is False
        assert result['attendance_data'] is None


class TestBiometricControllerIntegration:
    """Integration tests for biometric controller."""
    
    def test_successful_biometric_verification(self, test_db, mock_user):
        """Test successful biometric verification flow."""
        # Setup user and biometric template
        user_model = UserModel(
            id=uuid4(),
            name=mock_user.name,
            email="test@example.com",
            role=mock_user.role,
            is_active=mock_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        biometric_template = BiometricTemplate(
            id=uuid4(),
            user_id=user_model.id,
            modality="FINGERPRINT",
            template_hash="mock_template_hash",
            confidence_score=0.95
        )
        test_db.add(biometric_template)
        test_db.flush()
        
        # Mock high confidence verification score
        verification_score = 0.95
        device_trust = True
        
        # Process biometric verification
        result = verify_and_process_biometric(
            mock_user.user_id,
            "FINGERPRINT",
            verification_score,
            device_trust
        )
        
        # Verify successful result
        assert result['success'] is True
        assert result['attendance_data'] is not None
    
    def test_biometric_verification_low_confidence(self, test_db, mock_user):
        """Test biometric verification with low confidence."""
        # Setup user
        user_model = UserModel(
            id=uuid4(),
            name=mock_user.name,
            email="test@example.com",
            role=mock_user.role,
            is_active=mock_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        # Mock low confidence verification score
        verification_score = 0.3
        device_trust = True
        
        # Process biometric verification
        result = verify_and_process_biometric(
            mock_user.user_id,
            "FINGERPRINT",
            verification_score,
            device_trust
        )
        
        # Verify rejection
        assert result['success'] is False
        assert result['attendance_data'] is None
    
    def test_biometric_verification_unsupported_method(self, test_db, mock_user):
        """Test biometric verification with unsupported method."""
        # Setup user
        user_model = UserModel(
            id=uuid4(),
            name=mock_user.name,
            email="test@example.com",
            role=mock_user.role,
            is_active=mock_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        # Mock verification with unsupported method
        verification_score = 0.95
        device_trust = True
        
        # Process biometric verification
        result = verify_and_process_biometric(
            mock_user.user_id,
            "UNSUPPORTED_METHOD",
            verification_score,
            device_trust
        )
        
        # Verify rejection
        assert result['success'] is False
        assert result['attendance_data'] is None
        assert 'unsupported' in result['message'].lower()


class TestAuditIntegration:
    """Integration tests for audit logging."""
    
    def test_attendance_audit_logging(self, test_db, mock_audit_logger, mock_user):
        """Test audit logging for attendance events."""
        # Setup user
        user_model = UserModel(
            id=uuid4(),
            name=mock_user.name,
            email="test@example.com",
            role=mock_user.role,
            is_active=mock_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        # Log attendance event
        mock_audit_logger.log_attendance_marked(test_db, user_model.id, "test_resource")
        
        # Verify audit logger was called
        mock_audit_logger.log.assert_called_once()
        call_args = mock_audit_logger.log.call_args
        assert call_args[0][0] == test_db
        assert call_args[0][1] == user_model.id
        assert call_args[0][2] == "test_resource"
    
    def test_biometric_audit_logging(self, test_db, mock_audit_logger, mock_user):
        """Test audit logging for biometric events."""
        # Setup user
        user_model = UserModel(
            id=uuid4(),
            name=mock_user.name,
            email="test@example.com",
            role=mock_user.role,
            is_active=mock_user.active
        )
        test_db.add(user_model)
        test_db.flush()
        
        # Log biometric verification event
        mock_audit_logger.log_biometric_verification(test_db, user_model.id, "fingerprint_sensor")
        
        # Verify audit logger was called
        mock_audit_logger.log.assert_called_once()
        call_args = mock_audit_logger.log.call_args
        assert call_args[0][0] == test_db
        assert call_args[0][1] == user_model.id
        assert call_args[0][2] == "fingerprint_sensor"
    
    def test_integrity_chain_with_audit_logs(self, test_db):
        """Test integrity chain verification with audit logs."""
        # Create audit logs
        logs = [
            {"action": "LOGIN", "user_id": uuid4()},
            {"action": "ATTENDANCE", "user_id": uuid4()},
            {"action": "LOGOUT", "user_id": uuid4()}
        ]
        
        # Create integrity chain
        chain_logs = []
        for i, log in enumerate(logs):
            previous_hash = chain_logs[i-1]['integrity_hash'] if i > 0 else ""
            chain_logs.append(IntegrityChain.create_log_entry(log, previous_hash))
        
        # Verify chain integrity
        is_valid = IntegrityChain.verify_chain(chain_logs)
        assert is_valid is True
        
        # Tamper with middle log
        chain_logs[1]['action'] = "TAMPERED"
        is_tampered = IntegrityChain.verify_chain(chain_logs)
        assert is_tampered is False


class TestDatabaseIntegration:
    """Integration tests for database operations."""
    
    def test_attendance_record_creation_and_retrieval(self, test_db):
        """Test attendance record creation and retrieval."""
        # Create attendance record
        attendance_record = create_attendance_record(
            user_id="test_user_123",
            method="FINGERPRINT",
            timestamp=datetime.now(timezone.utc)
        )
        
        # Save to database
        save_attendance(attendance_record)
        test_db.flush()
        
        # Retrieve and verify
        saved_record = test_db.query(AttendanceLog).first()
        assert saved_record is not None
        assert saved_record.user_id == "test_user_123"
        assert saved_record.method_used == "FINGERPRINT"
        assert saved_record.status == "PRESENT"
    
    def test_biometric_template_creation_and_retrieval(self, test_db):
        """Test biometric template creation and retrieval."""
        user_id = uuid4()
        
        # Create biometric template
        template = BiometricTemplate(
            id=uuid4(),
            user_id=user_id,
            modality="FINGERPRINT",
            template_hash="test_hash",
            confidence_score=0.95
        )
        
        # Save to database
        test_db.add(template)
        test_db.flush()
        
        # Retrieve and verify
        saved_template = test_db.query(BiometricTemplate).filter(
            BiometricTemplate.user_id == user_id
        ).first()
        assert saved_template is not None
        assert saved_template.modality == "FINGERPRINT"
        assert saved_template.template_hash == "test_hash"
        assert saved_template.confidence_score == 0.95
    
    def test_user_creation_and_authentication(self, test_db):
        """Test user creation and authentication flow."""
        # Create user
        user_id = uuid4()
        user_model = UserModel(
            id=user_id,
            name="Test User",
            email="test@example.com",
            role="USER",
            is_active=True
        )
        
        # Save to database
        test_db.add(user_model)
        test_db.flush()
        
        # Retrieve and verify
        retrieved_user = test_db.query(UserModel).filter(
            UserModel.id == user_id
        ).first()
        assert retrieved_user is not None
        assert retrieved_user.name == "Test User"
        assert retrieved_user.email == "test@example.com"
        assert retrieved_user.role == "USER"
        assert retrieved_user.is_active is True
