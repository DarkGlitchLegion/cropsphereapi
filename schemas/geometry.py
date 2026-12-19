from typing import Literal

from geoalchemy2.elements import WKBElement
from geoalchemy2.shape import to_shape
from pydantic import model_validator
from shapely.geometry import mapping, shape

from schemas.base import SchemaBase


Position = list[float]
LinearRing = list[Position]
PolygonCoordinates = list[LinearRing]
MultiPolygonCoordinates = list[PolygonCoordinates]


class PolygonGeometry(SchemaBase):
    type: Literal["Polygon"]
    coordinates: PolygonCoordinates

    @model_validator(mode="after")
    def validate_coordinates(self) -> "PolygonGeometry":
        _validate_geojson(self.model_dump(), "POLYGON")
        return self


class MultiPolygonGeometry(SchemaBase):
    type: Literal["MultiPolygon"]
    coordinates: MultiPolygonCoordinates

    @model_validator(mode="after")
    def validate_coordinates(self) -> "MultiPolygonGeometry":
        _validate_geojson(self.model_dump(), "MULTIPOLYGON")
        return self


def _validate_geojson(geojson: dict, expected_type: str) -> None:
    geometry = shape(geojson)
    if geometry.geom_type.upper() != expected_type:
        raise ValueError(f"Expected a {expected_type} geometry")
    if geometry.is_empty or not geometry.is_valid:
        raise ValueError("Geometry must be non-empty and valid")


def geometry_to_geojson(value: object) -> object:
    if isinstance(value, WKBElement):
        return mapping(to_shape(value))
    return value