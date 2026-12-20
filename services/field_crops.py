from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.farms import Farms
from models.fields import Fields
from models.field_crops import FieldCrops
from schemas.field_crops import FieldCropCreate, FieldCropUpdate
from services.base import CRUDService


class FieldCropService(CRUDService[FieldCrops, FieldCropCreate, FieldCropUpdate]):
	def __init__(self) -> None:
		super().__init__(FieldCrops)

	def _owned_query(self, owner_id: UUID):
		return (
			select(FieldCrops)
			.join(Fields, FieldCrops.field_id == Fields.id)
			.join(Farms, Fields.farm_id == Farms.id)
			.where(Farms.owner_id == owner_id)
		)

	def list_for_owner(
		self,
		db: Session,
		owner_id: UUID,
		*,
		offset: int = 0,
		limit: int = 100,
	) -> list[FieldCrops]:
		return list(
			db.scalars(self._owned_query(owner_id).offset(offset).limit(limit)).all()
		)

	def get_for_owner(
		self,
		db: Session,
		crop_id: UUID,
		owner_id: UUID,
	) -> FieldCrops | None:
		return db.scalar(self._owned_query(owner_id).where(FieldCrops.id == crop_id))

	def create_for_owner(
		self,
		db: Session,
		data: FieldCropCreate,
		owner_id: UUID,
	) -> FieldCrops | None:
		field = db.scalar(
			select(Fields.id)
			.join(Farms, Fields.farm_id == Farms.id)
			.where(Fields.id == data.field_id, Farms.owner_id == owner_id)
		)
		if field is None:
			return None
		return self.create(db, data)

	def update_for_owner(
		self,
		db: Session,
		crop_id: UUID,
		owner_id: UUID,
		data: FieldCropUpdate,
	) -> FieldCrops | None:
		crop = self.get_for_owner(db, crop_id, owner_id)
		if crop is None:
			return None

		values = self._model_values(data, exclude_unset=True)
		target_field_id = values.get("field_id", crop.field_id)
		field = db.scalar(
			select(Fields.id)
			.join(Farms, Fields.farm_id == Farms.id)
			.where(Fields.id == target_field_id, Farms.owner_id == owner_id)
		)
		if field is None:
			return None

		for name, value in values.items():
			setattr(crop, name, value)
		self._commit(db, crop)
		return crop

	def delete_for_owner(self, db: Session, crop_id: UUID, owner_id: UUID) -> bool:
		crop = self.get_for_owner(db, crop_id, owner_id)
		if crop is None:
			return False
		db.delete(crop)
		self._commit(db)
		return True


field_crop_service = FieldCropService()