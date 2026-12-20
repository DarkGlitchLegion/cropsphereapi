from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.farms import Farms
from models.fields import Fields
from schemas.fields import FieldCreate, FieldUpdate
from services.base import CRUDService


class FieldService(CRUDService[Fields, FieldCreate, FieldUpdate]):
	def __init__(self) -> None:
		super().__init__(Fields, geometry_fields={"boundary": "POLYGON"})

	def list_for_owner(
		self,
		db: Session,
		owner_id: UUID,
		*,
		offset: int = 0,
		limit: int = 100,
	) -> list[Fields]:
		statement = (
			select(Fields)
			.join(Farms, Fields.farm_id == Farms.id)
			.where(Farms.owner_id == owner_id)
			.offset(offset)
			.limit(limit)
		)
		return list(db.scalars(statement).all())

	def get_for_owner(
		self,
		db: Session,
		field_id: UUID,
		owner_id: UUID,
	) -> Fields | None:
		statement = (
			select(Fields)
			.join(Farms, Fields.farm_id == Farms.id)
			.where(Fields.id == field_id, Farms.owner_id == owner_id)
		)
		return db.scalar(statement)

	def create_for_owner(
		self,
		db: Session,
		data: FieldCreate,
		owner_id: UUID,
	) -> Fields | None:
		farm = db.scalar(
			select(Farms.id).where(
				Farms.id == data.farm_id,
				Farms.owner_id == owner_id,
			)
		)
		if farm is None:
			return None
		return self.create(db, data)

	def update_for_owner(
		self,
		db: Session,
		field_id: UUID,
		owner_id: UUID,
		data: FieldUpdate,
	) -> Fields | None:
		field = self.get_for_owner(db, field_id, owner_id)
		if field is None:
			return None

		values = self._model_values(data, exclude_unset=True)
		target_farm_id = values.get("farm_id", field.farm_id)
		farm = db.scalar(
			select(Farms.id).where(
				Farms.id == target_farm_id,
				Farms.owner_id == owner_id,
			)
		)
		if farm is None:
			return None

		for name, value in values.items():
			setattr(field, name, value)
		self._commit(db, field)
		return field

	def delete_for_owner(self, db: Session, field_id: UUID, owner_id: UUID) -> bool:
		field = self.get_for_owner(db, field_id, owner_id)
		if field is None:
			return False
		db.delete(field)
		self._commit(db)
		return True


field_service = FieldService()