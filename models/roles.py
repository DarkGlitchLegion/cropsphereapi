from datetime import datetime, timezone
import uuid
from sqlalchemy import Column, String, DateTime, Text, Uuid, Enum as SqlEnum
from database.base import Base

class Role(Base):
    __tablename__ = "roles"
    
    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(50), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc), onupdate=datetime.now(timezone.utc))

    def __repr__(self):
        return f"<Role(id={self.id}, name={self.name})>"