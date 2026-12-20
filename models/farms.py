from datetime import datetime, timezone
import uuid
from geoalchemy2 import Geometry
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Uuid, Numeric, Enum as SqlEnum
from database.base import Base

class Farms(Base):
    __tablename__ = "farms"
    
    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False)
    farm_name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    address = Column(String(200), nullable=True)
    municipality = Column(String(100), nullable=True)
    province = Column(String(100), nullable=True)
    total_area_ha = Column(Numeric(10, 2), nullable=True)
    boundary = Column(Geometry("MULTIPOLYGON", srid=4326), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Farms(id={self.id}, farm_name={self.farm_name})>"