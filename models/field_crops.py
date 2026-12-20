from datetime import datetime, timezone
import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Uuid, Enum as SqlEnum
from database.base import Base

class FieldCrops(Base):
    __tablename__ = "field_crops"
    
    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_id = Column(Uuid(as_uuid=True), ForeignKey("fields.id"), nullable=False)
    crop_type_id = Column(Uuid(as_uuid=True), ForeignKey("crop_types.id"), nullable=False)
    planting_date = Column(DateTime(timezone=True), nullable=False)
    expected_harvest_date = Column(DateTime(timezone=True), nullable=True)
    actual_harvest_date = Column(DateTime(timezone=True), nullable=True)
    planting_method = Column(String(50), nullable=True)
    status = Column(SqlEnum('planted', 'growing', 'harvested', 'failed', name='field_crop_status'), default='planted', nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))

    def __repr__(self):
        return f"<FieldCrops(id={self.id}, crop_code={self.crop_code})>"