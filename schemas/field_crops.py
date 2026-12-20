from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field

from schemas.base import SchemaBase


FieldCropStatus = Literal["planted", "growing", "harvested", "failed"]


class FieldCropBase(SchemaBase):
    field_id: UUID
    crop_type_id: UUID
    planting_date: datetime
    expected_harvest_date: datetime | None = None
    actual_harvest_date: datetime | None = None
    estimated_harvest_count: int | None = Field(default=None, ge=0)
    planting_method: str | None = Field(default=None, max_length=50)
    status: FieldCropStatus = "planted"


class FieldCropCreate(FieldCropBase):
    pass


class FieldCropUpdate(SchemaBase):
    field_id: UUID | None = None
    crop_type_id: UUID | None = None
    planting_date: datetime | None = None
    expected_harvest_date: datetime | None = None
    actual_harvest_date: datetime | None = None
    estimated_harvest_count: int | None = Field(default=None, ge=0)
    planting_method: str | None = Field(default=None, max_length=50)
    status: FieldCropStatus | None = None


class FieldCropRead(FieldCropBase):
    id: UUID
    created_at: datetime
    updated_at: datetime