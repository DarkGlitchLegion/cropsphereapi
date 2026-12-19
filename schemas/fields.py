from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import Field, field_validator

from schemas.base import SchemaBase
from schemas.geometry import PolygonGeometry, geometry_to_geojson


class FieldBase(SchemaBase):
    farm_id: UUID
    field_name: str = Field(max_length=100)
    area_ha: Decimal | None = None
    boundary: PolygonGeometry | None = None
    elevation_m: Decimal | None = None
    slope_degree: Decimal | None = None


class FieldCreate(FieldBase):
    pass


class FieldUpdate(SchemaBase):
    farm_id: UUID | None = None
    field_name: str | None = Field(default=None, max_length=100)
    area_ha: Decimal | None = None
    boundary: PolygonGeometry | None = None
    elevation_m: Decimal | None = None
    slope_degree: Decimal | None = None


class FieldRead(FieldBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    @field_validator("boundary", mode="before")
    @classmethod
    def serialize_boundary(cls, value: object) -> object:
        return geometry_to_geojson(value)