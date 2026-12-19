from datetime import datetime
from uuid import UUID

from schemas.base import SchemaBase


class UserRoleCreate(SchemaBase):
    user_id: UUID
    role_id: UUID


class UserRoleUpdate(SchemaBase):
    user_id: UUID | None = None
    role_id: UUID | None = None


class UserRoleRead(UserRoleCreate):
    id: UUID
    created_at: datetime
    updated_at: datetime