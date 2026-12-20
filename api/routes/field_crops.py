from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from api.dependencies import CurrentUser, DbSession, user_has_any_role
from api.routes.common import not_found
from schemas.field_crops import FieldCropCreate, FieldCropRead, FieldCropUpdate
from services import field_crop_service


router = APIRouter(prefix="/field-crops", tags=["field crops"])


@router.post("/", response_model=FieldCropRead, status_code=status.HTTP_201_CREATED)
def create_field_crop(
    payload: FieldCropCreate,
    db: DbSession,
    user: CurrentUser,
) -> FieldCropRead:
    crop = (
        field_crop_service.create(db, payload)
        if user_has_any_role(db, user.id, ("admin",))
        else field_crop_service.create_for_owner(db, payload, user.id)
    )
    if crop is None:
        not_found("Field")
    return crop


@router.get("/", response_model=list[FieldCropRead])
def list_field_crops(
    db: DbSession,
    user: CurrentUser,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[FieldCropRead]:
    if user_has_any_role(db, user.id, ("admin",)):
        return field_crop_service.list(db, offset=offset, limit=limit)
    return field_crop_service.list_for_owner(db, user.id, offset=offset, limit=limit)


@router.get("/{field_crop_id}", response_model=FieldCropRead)
def get_field_crop(
    field_crop_id: UUID,
    db: DbSession,
    user: CurrentUser,
) -> FieldCropRead:
    field_crop = (
        field_crop_service.get(db, field_crop_id)
        if user_has_any_role(db, user.id, ("admin",))
        else field_crop_service.get_for_owner(db, field_crop_id, user.id)
    )
    if field_crop is None:
        not_found("Field crop")
    return field_crop


@router.patch("/{field_crop_id}", response_model=FieldCropRead)
def update_field_crop(
    field_crop_id: UUID,
    payload: FieldCropUpdate,
    db: DbSession,
    user: CurrentUser,
) -> FieldCropRead:
    field_crop = (
        field_crop_service.update(db, field_crop_id, payload)
        if user_has_any_role(db, user.id, ("admin",))
        else field_crop_service.update_for_owner(db, field_crop_id, user.id, payload)
    )
    if field_crop is None:
        not_found("Field crop")
    return field_crop


@router.delete("/{field_crop_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_field_crop(
    field_crop_id: UUID,
    db: DbSession,
    user: CurrentUser,
) -> Response:
    deleted = (
        field_crop_service.delete(db, field_crop_id)
        if user_has_any_role(db, user.id, ("admin",))
        else field_crop_service.delete_for_owner(db, field_crop_id, user.id)
    )
    if not deleted:
        not_found("Field crop")
    return Response(status_code=status.HTTP_204_NO_CONTENT)