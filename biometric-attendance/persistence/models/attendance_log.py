import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class AttendanceLog(Base):
    __tablename__ = 'attendance_logs'
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    
    timestamp = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
    
    status = Column(
        String(50),
        nullable=False
    )
    
    modality_used = Column(
        String(50),
        nullable=False
    )
    
    confidence_score = Column(
        Float,
        nullable=False
    )
    
    def __repr__(self) -> str:
        return (
            f"AttendanceLog(id={self.id}, user_id={self.user_id}, "
            f"status='{self.status}', modality='{self.modality_used}', "
            f"confidence={self.confidence_score}, timestamp={self.timestamp})"
        )
