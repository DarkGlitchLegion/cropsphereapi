from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from api.dependencies import CurrentUser, DbSession, user_has_any_role
from api.routes.common import not_found
from schemas.fields import FieldCreate, FieldRead, FieldUpdate
from services import field_service


router = APIRouter(prefix="/fields", tags=["fields"])


@router.post("/", response_model=FieldRead, status_code=status.HTTP_201_CREATED)
def create_field(payload: FieldCreate, db: DbSession, user: CurrentUser) -> FieldRead:
    field = (
        field_service.create(db, payload)
        if user_has_any_role(db, user.id, ("admin",))
        else field_service.create_for_owner(db, payload, user.id)
    )
    if field is None:
        not_found("Farm")
    return field


@router.get("/", response_model=list[FieldRead])
def list_fields(
    db: DbSession,
    user: CurrentUser,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[FieldRead]:
    if user_has_any_role(db, user.id, ("admin",)):
        return field_service.list(db, offset=offset, limit=limit)
    return field_service.list_for_owner(db, user.id, offset=offset, limit=limit)


@router.get("/{field_id}", response_model=FieldRead)
def get_field(field_id: UUID, db: DbSession, user: CurrentUser) -> FieldRead:
    field = (
        field_service.get(db, field_id)
        if user_has_any_role(db, user.id, ("admin",))
        else field_service.get_for_owner(db, field_id, user.id)
    )
    if field is None:
        not_found("Field")
    return field


@router.patch("/{field_id}", response_model=FieldRead)
def update_field(
    field_id: UUID,
    payload: FieldUpdate,
    db: DbSession,
    user: CurrentUser,
) -> FieldRead:
    field = (
        field_service.update(db, field_id, payload)
        if user_has_any_role(db, user.id, ("admin",))
        else field_service.update_for_owner(db, field_id, user.id, payload)
    )
    if field is None:
        not_found("Field")
    return field


@router.delete("/{field_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_field(field_id: UUID, db: DbSession, user: CurrentUser) -> Response:
    deleted = (
        field_service.delete(db, field_id)
        if user_has_any_role(db, user.id, ("admin",))
        else field_service.delete_for_owner(db, field_id, user.id)
    )
    if not deleted:
        not_found("Field")
    return Response(status_code=status.HTTP_204_NO_CONTENT)