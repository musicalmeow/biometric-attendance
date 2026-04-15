from typing import List
from uuid import UUID
from sqlalchemy.orm import Session
from persistence.models.audit_log import AuditLog


class AuditRepository:
    """Repository for audit log database operations."""
    
    def log_event(self, db: Session, audit_log: AuditLog) -> AuditLog:
        """
        Log audit event.
        
        Args:
            db: Database session
            audit_log: AuditLog instance to log
        
        Returns:
            Created AuditLog instance
        """
        db.add(audit_log)
        db.flush()
        return audit_log
    
    def get_logs(
        self, 
        db: Session, 
        limit: int = 100, 
        offset: int = 0
    ) -> List[AuditLog]:
        """
        Get audit logs with pagination.
        
        Args:
            db: Database session
            limit: Maximum number of records to return
            offset: Number of records to skip
        
        Returns:
            List of AuditLog instances
        """
        return db.query(AuditLog).order_by(
            AuditLog.timestamp.desc()
        ).offset(offset).limit(limit).all()
    
    def get_logs_by_actor(
        self, 
        db: Session, 
        actor_id: UUID, 
        limit: int = 100, 
        offset: int = 0
    ) -> List[AuditLog]:
        """
        Get audit logs for specific actor.
        
        Args:
            db: Database session
            actor_id: Actor UUID to filter by
            limit: Maximum number of records to return
            offset: Number of records to skip
        
        Returns:
            List of AuditLog instances for the actor
        """
        return db.query(AuditLog).filter(
            AuditLog.actor_id == actor_id
        ).order_by(
            AuditLog.timestamp.desc()
        ).offset(offset).limit(limit).all()
    
    def get_logs_by_action(
        self, 
        db: Session, 
        action: str, 
        limit: int = 100, 
        offset: int = 0
    ) -> List[AuditLog]:
        """
        Get audit logs for specific action.
        
        Args:
            db: Database session
            action: Action string to filter by
            limit: Maximum number of records to return
            offset: Number of records to skip
        
        Returns:
            List of AuditLog instances for the action
        """
        return db.query(AuditLog).filter(
            AuditLog.action == action
        ).order_by(
            AuditLog.timestamp.desc()
        ).offset(offset).limit(limit).all()
    
    def get_logs_by_date_range(
        self, 
        db: Session, 
        start_date, 
        end_date, 
        limit: int = 100, 
        offset: int = 0
    ) -> List[AuditLog]:
        """
        Get audit logs within date range.
        
        Args:
            db: Database session
            start_date: Start date for filtering
            end_date: End date for filtering
            limit: Maximum number of records to return
            offset: Number of records to skip
        
        Returns:
            List of AuditLog instances within date range
        """
        return db.query(AuditLog).filter(
            AuditLog.timestamp >= start_date,
            AuditLog.timestamp <= end_date
        ).order_by(
            AuditLog.timestamp.desc()
        ).offset(offset).limit(limit).all()
    
    def count_logs(self, db: Session) -> int:
        """
        Get total count of audit logs.
        
        Args:
            db: Database session
        
        Returns:
            Total number of audit log records
        """
        return db.query(AuditLog).count()
    
    def count_logs_by_actor(self, db: Session, actor_id: UUID) -> int:
        """
        Get count of audit logs for specific actor.
        
        Args:
            db: Database session
            actor_id: Actor UUID to count by
        
        Returns:
            Number of audit log records for the actor
        """
        return db.query(AuditLog).filter(
            AuditLog.actor_id == actor_id
        ).count()
