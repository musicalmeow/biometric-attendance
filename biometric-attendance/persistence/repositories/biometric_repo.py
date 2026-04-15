from typing import Optional, List
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import and_
from persistence.models.biometric_template import BiometricTemplate


class BiometricRepository:
    """Repository for biometric template database operations."""
    
    def get_by_user_and_modality(
        self, 
        db: Session, 
        user_id: UUID, 
        modality: str
    ) -> Optional[BiometricTemplate]:
        """
        Get biometric template by user ID and modality.
        
        Args:
            db: Database session
            user_id: User UUID
            modality: Biometric modality (face/fingerprint)
        
        Returns:
            BiometricTemplate if found, None otherwise
        """
        return db.query(BiometricTemplate).filter(
            and_(
                BiometricTemplate.user_id == user_id,
                BiometricTemplate.modality == modality
            )
        ).first()
    
    def create_template(self, db: Session, biometric_template: BiometricTemplate) -> BiometricTemplate:
        """
        Create new biometric template.
        
        Args:
            db: Database session
            biometric_template: BiometricTemplate instance to create
        
        Returns:
            Created BiometricTemplate instance
        """
        db.add(biometric_template)
        db.flush()
        return biometric_template
    
    def delete_template(self, db: Session, template_id: UUID) -> bool:
        """
        Delete biometric template by ID.
        
        Args:
            db: Database session
            template_id: Template UUID to delete
        
        Returns:
            True if deleted, False if not found
        """
        template = db.query(BiometricTemplate).filter(
            BiometricTemplate.id == template_id
        ).first()
        
        if template:
            db.delete(template)
            db.flush()
            return True
        
        return False
    
    def get_user_templates(self, db: Session, user_id: UUID) -> List[BiometricTemplate]:
        """
        Get all biometric templates for a user.
        
        Args:
            db: Database session
            user_id: User UUID
        
        Returns:
            List of BiometricTemplate instances
        """
        return db.query(BiometricTemplate).filter(
            BiometricTemplate.user_id == user_id
        ).all()
    
    def update_template(
        self, 
        db: Session, 
        template_id: UUID, 
        **kwargs
    ) -> Optional[BiometricTemplate]:
        """
        Update biometric template fields.
        
        Args:
            db: Database session
            template_id: Template UUID to update
            **kwargs: Fields to update
        
        Returns:
            Updated BiometricTemplate if found, None otherwise
        """
        template = db.query(BiometricTemplate).filter(
            BiometricTemplate.id == template_id
        ).first()
        
        if template:
            for key, value in kwargs.items():
                if hasattr(template, key):
                    setattr(template, key, value)
            db.flush()
        
        return template
