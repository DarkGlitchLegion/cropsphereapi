from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field

from schemas.base import SchemaBase


CropStatus = Literal["active", "inactive"]


class CropTypeBase(SchemaBase):
    crop_code: str = Field(max_length=50)
    common_name: str = Field(max_length=100)
    scientific_name: str | None = Field(default=None, max_length=100)
    crop_family: str | None = Field(default=None, max_length=100)
    description: str | None = None
    is_active: CropStatus = "active"


class CropTypeCreate(CropTypeBase):
    pass


class CropTypeUpdate(SchemaBase):
    crop_code: str | None = Field(default=None, max_length=50)
    common_name: str | None = Field(default=None, max_length=100)
    scientific_name: str | None = Field(default=None, max_length=100)
    crop_family: str | None = Field(default=None, max_length=100)
    description: str | None = None
    is_active: CropStatus | None = None


class CropTypeRead(CropTypeBase):
    id: UUID
    created_at: datetime
    updated_at: datetime