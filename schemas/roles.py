from datetime import datetime
from uuid import UUID

from pydantic import Field

from schemas.base import SchemaBase


class RoleBase(SchemaBase):
    name: str = Field(max_length=50)
    description: str | None = None


class RoleCreate(RoleBase):
    pass


class RoleUpdate(SchemaBase):
    name: str | None = Field(default=None, max_length=50)
    description: str | None = None


class RoleRead(RoleBase):
    id: UUID
    created_at: datetime
    updated_at: datetime