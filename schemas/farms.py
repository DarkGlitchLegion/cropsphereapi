from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import Field, field_validator

from schemas.base import SchemaBase
from schemas.geometry import MultiPolygonGeometry, geometry_to_geojson


class FarmBase(SchemaBase):
    owner_id: UUID
    farm_name: str = Field(max_length=100)
    description: str | None = None
    address: str | None = Field(default=None, max_length=200)
    municipality: str | None = Field(default=None, max_length=100)
    province: str | None = Field(default=None, max_length=100)
    total_area_ha: Decimal | None = None
    boundary: MultiPolygonGeometry | None = None


class FarmCreate(SchemaBase):
    farm_name: str = Field(max_length=100)
    description: str | None = None
    address: str | None = Field(default=None, max_length=200)
    municipality: str | None = Field(default=None, max_length=100)
    province: str | None = Field(default=None, max_length=100)
    total_area_ha: Decimal | None = None
    boundary: MultiPolygonGeometry | None = None


class FarmUpdate(SchemaBase):
    farm_name: str | None = Field(default=None, max_length=100)
    description: str | None = None
    address: str | None = Field(default=None, max_length=200)
    municipality: str | None = Field(default=None, max_length=100)
    province: str | None = Field(default=None, max_length=100)
    total_area_ha: Decimal | None = None
    boundary: MultiPolygonGeometry | None = None


class FarmRead(FarmBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    @field_validator("boundary", mode="before")
    @classmethod
    def serialize_boundary(cls, value: object) -> object:
        return geometry_to_geojson(value)