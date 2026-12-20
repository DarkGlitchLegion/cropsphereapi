from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from api.dependencies import CurrentUser, DbSession, user_has_any_role
from api.routes.common import not_found
from schemas.farms import FarmCreate, FarmRead, FarmUpdate
from services import farm_service


router = APIRouter(prefix="/farms", tags=["farms"])


@router.post("/", response_model=FarmRead, status_code=status.HTTP_201_CREATED)
def create_farm(payload: FarmCreate, db: DbSession, user: CurrentUser) -> FarmRead:
    return farm_service.create_for_owner(db, payload, user.id)


@router.get("/", response_model=list[FarmRead])
def list_farms(
    db: DbSession,
    user: CurrentUser,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[FarmRead]:
    if user_has_any_role(db, user.id, ("admin",)):
        return farm_service.list(db, offset=offset, limit=limit)
    return farm_service.list_for_owner(db, user.id, offset=offset, limit=limit)


@router.get("/{farm_id}", response_model=FarmRead)
def get_farm(farm_id: UUID, db: DbSession, user: CurrentUser) -> FarmRead:
    farm = (
        farm_service.get(db, farm_id)
        if user_has_any_role(db, user.id, ("admin",))
        else farm_service.get_for_owner(db, farm_id, user.id)
    )
    if farm is None:
        not_found("Farm")
    return farm


@router.patch("/{farm_id}", response_model=FarmRead)
def update_farm(
    farm_id: UUID,
    payload: FarmUpdate,
    db: DbSession,
    user: CurrentUser,
) -> FarmRead:
    farm = (
        farm_service.update(db, farm_id, payload)
        if user_has_any_role(db, user.id, ("admin",))
        else farm_service.update_for_owner(db, farm_id, user.id, payload)
    )
    if farm is None:
        not_found("Farm")
    return farm


@router.delete("/{farm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_farm(farm_id: UUID, db: DbSession, user: CurrentUser) -> Response:
    deleted = (
        farm_service.delete(db, farm_id)
        if user_has_any_role(db, user.id, ("admin",))
        else farm_service.delete_for_owner(db, farm_id, user.id)
    )
    if not deleted:
        not_found("Farm")
    return Response(status_code=status.HTTP_204_NO_CONTENT)