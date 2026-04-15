import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class AuditLog(Base):
    __tablename__ = 'audit_logs'
    
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    
    actor_id = Column(
        UUID(as_uuid=True),
        nullable=True,
        index=True
    )
    
    action = Column(
        String(100),
        nullable=False
    )
    
    resource = Column(
        String(255),
        nullable=True
    )
    
    ip_address = Column(
        String(45),
        nullable=True
    )
    
    timestamp = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
    
    def __repr__(self) -> str:
        return (
            f"AuditLog(id={self.id}, actor_id={self.actor_id}, "
            f"action='{self.action}', resource='{self.resource}', "
            f"ip_address='{self.ip_address}', timestamp={self.timestamp})"
        )
