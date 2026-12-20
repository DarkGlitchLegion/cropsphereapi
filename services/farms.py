from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.farms import Farms
from schemas.farms import FarmCreate, FarmUpdate
from services.base import CRUDService


class FarmService(CRUDService[Farms, FarmCreate, FarmUpdate]):
	def __init__(self) -> None:
		super().__init__(Farms, geometry_fields={"boundary": "MULTIPOLYGON"})

	def create_for_owner(self, db: Session, data: FarmCreate, owner_id: UUID) -> Farms:
		values = self._model_values(data)
		values["owner_id"] = owner_id
		farm = self.model(**values)
		db.add(farm)
		self._commit(db, farm)
		return farm

	def list_for_owner(
		self,
		db: Session,
		owner_id: UUID,
		*,
		offset: int = 0,
		limit: int = 100,
	) -> list[Farms]:
		statement = (
			select(Farms)
			.where(Farms.owner_id == owner_id)
			.offset(offset)
			.limit(limit)
		)
		return list(db.scalars(statement).all())

	def get_for_owner(self, db: Session, farm_id: UUID, owner_id: UUID) -> Farms | None:
		statement = select(Farms).where(
			Farms.id == farm_id,
			Farms.owner_id == owner_id,
		)
		return db.scalar(statement)

	def update_for_owner(
		self,
		db: Session,
		farm_id: UUID,
		owner_id: UUID,
		data: FarmUpdate,
	) -> Farms | None:
		farm = self.get_for_owner(db, farm_id, owner_id)
		if farm is None:
			return None
		for field, value in self._model_values(data, exclude_unset=True).items():
			setattr(farm, field, value)
		self._commit(db, farm)
		return farm

	def delete_for_owner(self, db: Session, farm_id: UUID, owner_id: UUID) -> bool:
		farm = self.get_for_owner(db, farm_id, owner_id)
		if farm is None:
			return False
		db.delete(farm)
		self._commit(db)
		return True


farm_service = FarmService()