from typing import List, Optional
from datetime import datetime, date
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, cast, Date
from persistence.models.attendance_log import AttendanceLog


class AttendanceRepository:
    """Repository for attendance log database operations."""
    
    def log_attendance(self, db: Session, attendance_log: AttendanceLog) -> AttendanceLog:
        """
        Log attendance record.
        
        Args:
            db: Database session
            attendance_log: AttendanceLog instance to log
        
        Returns:
            Created AttendanceLog instance
        """
        db.add(attendance_log)
        db.flush()
        return attendance_log
    
    def get_user_attendance(
        self, 
        db: Session, 
        user_id: UUID, 
        start_date: Optional[date] = None, 
        end_date: Optional[date] = None
    ) -> List[AttendanceLog]:
        """
        Get attendance records for a user within date range.
        
        Args:
            db: Database session
            user_id: User UUID
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            List of AttendanceLog instances
        """
        query = db.query(AttendanceLog).filter(
            AttendanceLog.user_id == user_id
        )
        
        if start_date:
            query = query.filter(
                cast(AttendanceLog.timestamp, Date) >= start_date
            )
        
        if end_date:
            query = query.filter(
                cast(AttendanceLog.timestamp, Date) <= end_date
            )
        
        return query.order_by(AttendanceLog.timestamp.desc()).all()
    
    def get_daily_attendance(self, db: Session, date: date) -> List[AttendanceLog]:
        """
        Get all attendance records for a specific date.
        
        Args:
            db: Database session
            date: Date to filter attendance records
        
        Returns:
            List of AttendanceLog instances for the date
        """
        return db.query(AttendanceLog).filter(
            cast(AttendanceLog.timestamp, Date) == date
        ).order_by(AttendanceLog.timestamp.desc()).all()
    
    def get_attendance_by_status(
        self, 
        db: Session, 
        status: str, 
        start_date: Optional[date] = None, 
        end_date: Optional[date] = None
    ) -> List[AttendanceLog]:
        """
        Get attendance records by status within date range.
        
        Args:
            db: Database session
            status: Attendance status to filter
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            List of AttendanceLog instances
        """
        query = db.query(AttendanceLog).filter(
            AttendanceLog.status == status
        )
        
        if start_date:
            query = query.filter(
                cast(AttendanceLog.timestamp, Date) >= start_date
            )
        
        if end_date:
            query = query.filter(
                cast(AttendanceLog.timestamp, Date) <= end_date
            )
        
        return query.order_by(AttendanceLog.timestamp.desc()).all()
    
    def get_attendance_stats(
        self, 
        db: Session, 
        start_date: Optional[date] = None, 
        end_date: Optional[date] = None
    ) -> dict:
        """
        Get attendance statistics for date range.
        
        Args:
            db: Database session
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            Dictionary with attendance statistics
        """
        query = db.query(AttendanceLog)
        
        if start_date:
            query = query.filter(
                cast(AttendanceLog.timestamp, Date) >= start_date
            )
        
        if end_date:
            query = query.filter(
                cast(AttendanceLog.timestamp, Date) <= end_date
            )
        
        total_records = query.count()
        present_records = query.filter(
            AttendanceLog.status == 'present'
        ).count()
        rejected_records = query.filter(
            AttendanceLog.status == 'rejected'
        ).count()
        
        return {
            'total_records': total_records,
            'present_records': present_records,
            'rejected_records': rejected_records,
            'attendance_rate': (present_records / total_records * 100) if total_records > 0 else 0
        }
    
    def get_unique_users_by_date_range(
        self, 
        db: Session, 
        start_date: date, 
        end_date: date
    ) -> List[UUID]:
        """
        Get unique user IDs who marked attendance in date range.
        
        Args:
            db: Database session
            start_date: Start date
            end_date: End date
        
        Returns:
            List of unique user UUIDs
        """
        result = db.query(AttendanceLog.user_id).filter(
            and_(
                cast(AttendanceLog.timestamp, Date) >= start_date,
                cast(AttendanceLog.timestamp, Date) <= end_date
            )
        ).distinct().all()
        
        return [row.user_id for row in result]
    
    def get_modality_usage_stats(
        self, 
        db: Session, 
        start_date: Optional[date] = None, 
        end_date: Optional[date] = None
    ) -> dict:
        """
        Get biometric modality usage statistics.
        
        Args:
            db: Database session
            start_date: Start date filter (optional)
            end_date: End date filter (optional)
        
        Returns:
            Dictionary with modality usage statistics
        """
        query = db.query(
            AttendanceLog.modality_used,
            func.count(AttendanceLog.id).label('count')
        )
        
        if start_date:
            query = query.filter(
                cast(AttendanceLog.timestamp, Date) >= start_date
            )
        
        if end_date:
            query = query.filter(
                cast(AttendanceLog.timestamp, Date) <= end_date
            )
        
        results = query.group_by(AttendanceLog.modality_used).all()
        
        return {
            row.modality_used: row.count 
            for row in results
        }
