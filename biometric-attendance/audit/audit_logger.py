from uuid import UUID
from sqlalchemy.orm import Session
from persistence.repositories.audit_repo import AuditRepository
from persistence.models.audit_log import AuditLog


class AuditLogger:
    """Audit logging service for security and compliance tracking."""
    
    def __init__(self, audit_repository: AuditRepository):
        self.audit_repository = audit_repository
    
    def log(
        self, 
        db: Session, 
        actor_id: UUID, 
        action: str, 
        resource: str = None, 
        ip_address: str = None
    ) -> AuditLog:
        """
        Log audit event.
        
        Args:
            db: Database session
            actor_id: User UUID who performed the action
            action: Action description
            resource: Resource affected (optional)
            ip_address: IP address of the actor (optional)
        
        Returns:
            Created AuditLog instance
        """
        audit_log = AuditLog(
            actor_id=actor_id,
            action=action,
            resource=resource,
            ip_address=ip_address
        )
        
        return self.audit_repository.log_event(db, audit_log)
    
    def log_login(self, db: Session, actor_id: UUID, ip_address: str = None) -> AuditLog:
        """
        Log user login event.
        
        Args:
            db: Database session
            actor_id: User UUID who logged in
            ip_address: IP address of the login (optional)
        
        Returns:
            Created AuditLog instance
        """
        return self.log(
            db=db,
            actor_id=actor_id,
            action='USER_LOGIN',
            ip_address=ip_address
        )
    
    def log_logout(self, db: Session, actor_id: UUID, ip_address: str = None) -> AuditLog:
        """
        Log user logout event.
        
        Args:
            db: Database session
            actor_id: User UUID who logged out
            ip_address: IP address of the logout (optional)
        
        Returns:
            Created AuditLog instance
        """
        return self.log(
            db=db,
            actor_id=actor_id,
            action='USER_LOGOUT',
            ip_address=ip_address
        )
    
    def log_attendance_marked(
        self, 
        db: Session, 
        actor_id: UUID, 
        resource: str = None
    ) -> AuditLog:
        """
        Log attendance marked event.
        
        Args:
            db: Database session
            actor_id: User UUID who marked attendance
            resource: Resource identifier (optional)
        
        Returns:
            Created AuditLog instance
        """
        return self.log(
            db=db,
            actor_id=actor_id,
            action='ATTENDANCE_MARKED',
            resource=resource
        )
    
    def log_biometric_verification(
        self, 
        db: Session, 
        actor_id: UUID, 
        resource: str = None
    ) -> AuditLog:
        """
        Log biometric verification event.
        
        Args:
            db: Database session
            actor_id: User UUID who performed verification
            resource: Biometric resource identifier (optional)
        
        Returns:
            Created AuditLog instance
        """
        return self.log(
            db=db,
            actor_id=actor_id,
            action='BIOMETRIC_VERIFICATION',
            resource=resource
        )
    
    def log_biometric_enrollment(
        self, 
        db: Session, 
        actor_id: UUID, 
        resource: str = None
    ) -> AuditLog:
        """
        Log biometric enrollment event.
        
        Args:
            db: database session
            actor_id: User UUID who enrolled biometric
            resource: Biometric resource identifier (optional)
        
        Returns:
            Created AuditLog instance
        """
        return self.log(
            db=db,
            actor_id=actor_id,
            action='BIOMETRIC_ENROLLMENT',
            resource=resource
        )
    
    def log_admin_action(
        self, 
        db: Session, 
        actor_id: UUID, 
        action: str, 
        resource: str = None
    ) -> AuditLog:
        """
        Log admin action event.
        
        Args:
            db: Database session
            actor_id: Admin user UUID who performed action
            action: Specific admin action performed
            resource: Resource affected (optional)
        
        Returns:
            Created AuditLog instance
        """
        return self.log(
            db=db,
            actor_id=actor_id,
            action=f'ADMIN_{action.upper()}',
            resource=resource
        )
    
    def log_failed_login(
        self, 
        db: Session, 
        actor_id: UUID = None, 
        ip_address: str = None
    ) -> AuditLog:
        """
        Log failed login attempt.
        
        Args:
            db: Database session
            actor_id: User UUID attempted (optional)
            ip_address: IP address of the attempt (optional)
        
        Returns:
            Created AuditLog instance
        """
        return self.log(
            db=db,
            actor_id=actor_id,
            action='FAILED_LOGIN',
            ip_address=ip_address
        )
    
    def log_access_denied(
        self, 
        db: Session, 
        actor_id: UUID = None, 
        resource: str = None, 
        ip_address: str = None
    ) -> AuditLog:
        """
        Log access denied event.
        
        Args:
            db: Database session
            actor_id: User UUID attempted access (optional)
            resource: Resource access was denied to (optional)
            ip_address: IP address of the attempt (optional)
        
        Returns:
            Created AuditLog instance
        """
        return self.log(
            db=db,
            actor_id=actor_id,
            action='ACCESS_DENIED',
            resource=resource,
            ip_address=ip_address
        )