from datetime import datetime, timezone
import uuid
from sqlalchemy import Column, String, DateTime, Text, Uuid, Enum as SqlEnum
from database.base import Base

class CropType(Base):
    __tablename__ = "crop_types"
    
    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    crop_code = Column(String(50), unique=True, nullable=False)
    common_name = Column(String(100), nullable=False)
    scientific_name = Column(String(100), nullable=True)
    crop_family = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)
    is_active = Column(SqlEnum('active', 'inactive', name='crop_status'), default='active', nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))

    def __repr__(self):
        return f"<CropType(id={self.id}, crop_name={self.crop_name})>"