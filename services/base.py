from typing import Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from geoalchemy2.shape import from_shape
from shapely.geometry import shape

from database.base import Base


ModelT = TypeVar("ModelT", bound=Base)
CreateSchemaT = TypeVar("CreateSchemaT", bound=BaseModel)
UpdateSchemaT = TypeVar("UpdateSchemaT", bound=BaseModel)


class ConflictError(Exception):
    pass


class CRUDService(Generic[ModelT, CreateSchemaT, UpdateSchemaT]):
    def __init__(
        self,
        model: type[ModelT],
        geometry_fields: dict[str, str] | None = None,
    ) -> None:
        self.model = model
        self.geometry_fields = geometry_fields or {}

    def get(self, db: Session, object_id: UUID) -> ModelT | None:
        return db.get(self.model, object_id)

    def list(self, db: Session, *, offset: int = 0, limit: int = 100) -> list[ModelT]:
        statement = select(self.model).offset(offset).limit(limit)
        return list(db.scalars(statement).all())

    def create(self, db: Session, data: CreateSchemaT) -> ModelT:
        instance = self.model(**self._model_values(data))
        db.add(instance)
        self._commit(db, instance)
        return instance

    def update(
        self,
        db: Session,
        object_id: UUID,
        data: UpdateSchemaT,
    ) -> ModelT | None:
        instance = self.get(db, object_id)
        if instance is None:
            return None

        for field, value in self._model_values(data, exclude_unset=True).items():
            setattr(instance, field, value)

        self._commit(db, instance)
        return instance

    def delete(self, db: Session, object_id: UUID) -> bool:
        instance = self.get(db, object_id)
        if instance is None:
            return False

        db.delete(instance)
        self._commit(db)
        return True

    @staticmethod
    def _commit(db: Session, instance: ModelT | None = None) -> None:
        try:
            db.commit()
            if instance is not None:
                db.refresh(instance)
        except IntegrityError as error:
            db.rollback()
            sqlstate = getattr(error.orig, "sqlstate", None)
            sqlite_error = getattr(error.orig, "sqlite_errorname", "")
            if sqlstate in {"23503", "23505"} or sqlite_error.startswith(
                "SQLITE_CONSTRAINT_"
            ):
                raise ConflictError(
                    "The requested change conflicts with existing records."
                ) from error
            raise
        except Exception:
            db.rollback()
            raise

    def _model_values(
        self,
        data: BaseModel,
        *,
        exclude_unset: bool = False,
    ) -> dict:
        values = data.model_dump(exclude_unset=exclude_unset)
        for field, expected_type in self.geometry_fields.items():
            geojson = values.get(field)
            if geojson is None:
                continue

            geometry = shape(geojson)
            if geometry.geom_type.upper() != expected_type:
                raise ValueError(f"{field} must be a {expected_type} geometry")
            if geometry.is_empty or not geometry.is_valid:
                raise ValueError(f"{field} must be non-empty and valid")
            values[field] = from_shape(geometry, srid=4326)
        return values