from datetime import datetime, timezone
import uuid
from geoalchemy2 import Geometry
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Uuid, Numeric, Enum as SqlEnum
from database.base import Base

class Fields(Base):
    __tablename__ = "fields"
    
    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    farm_id = Column(Uuid(as_uuid=True), ForeignKey("farms.id"), nullable=False)
    field_name = Column(String(100), unique=True, nullable=False)
    area_ha = Column(Numeric(10, 2), nullable=True)
    boundary = Column(Geometry("POLYGON", srid=4326), nullable=True)
    elevation_m = Column(Numeric(8, 2), nullable=True)
    slope_degree = Column(Numeric(6, 2), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Fields(id={self.id}, field_name={self.field_name})>"