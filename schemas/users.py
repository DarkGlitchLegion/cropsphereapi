from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field

from schemas.base import SchemaBase


UserStatus = Literal["active", "inactive"]


class UserBase(SchemaBase):
    first_name: str = Field(max_length=50)
    middle_name: str | None = Field(default=None, max_length=50)
    last_name: str = Field(max_length=50)
    email: str = Field(max_length=100)
    is_active: UserStatus = "active"


class UserCreate(SchemaBase):
    first_name: str = Field(max_length=50)
    middle_name: str | None = Field(default=None, max_length=50)
    last_name: str = Field(max_length=50)
    email: str = Field(max_length=100)
    password: str = Field(min_length=8, max_length=128)


class UserUpdate(SchemaBase):
    first_name: str | None = Field(default=None, max_length=50)
    middle_name: str | None = Field(default=None, max_length=50)
    last_name: str | None = Field(default=None, max_length=50)
    email: str | None = Field(default=None, max_length=100)
    is_active: UserStatus | None = None


class UserRead(UserBase):
    id: UUID
    created_at: datetime
    updated_at: datetime