from datetime import datetime, timezone
import uuid
from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    String,
    Text,
    Uuid,
)
from database.base import Base

class FieldCrops(Base):
    __tablename__ = "field_crops"
    __table_args__ = (
        CheckConstraint(
            "estimated_harvest_count IS NULL OR estimated_harvest_count >= 0",
            name="ck_field_crops_estimated_harvest_count_nonnegative",
        ),
    )
    
    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    field_id = Column(Uuid(as_uuid=True), ForeignKey("fields.id"), nullable=False)
    crop_type_id = Column(Uuid(as_uuid=True), ForeignKey("crop_types.id"), nullable=False)
    planting_date = Column(DateTime(timezone=True), nullable=False)
    expected_harvest_date = Column(DateTime(timezone=True), nullable=True)
    actual_harvest_date = Column(DateTime(timezone=True), nullable=True)
    estimated_harvest_count = Column(Integer, nullable=True)
    planting_method = Column(String(50), nullable=True)
    status = Column(SqlEnum('planted', 'growing', 'harvested', 'failed', name='field_crop_status'), default='planted', nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))

    def __repr__(self):
        return f"<FieldCrops(id={self.id}, crop_code={self.crop_code})>"