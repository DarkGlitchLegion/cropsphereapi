from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from api.routes.common import DbSession, not_found
from schemas.fields import FieldCreate, FieldRead, FieldUpdate
from services import field_service


router = APIRouter(prefix="/fields", tags=["fields"])


@router.post("/", response_model=FieldRead, status_code=status.HTTP_201_CREATED)
def create_field(payload: FieldCreate, db: DbSession) -> FieldRead:
    return field_service.create(db, payload)


@router.get("/", response_model=list[FieldRead])
def list_fields(
    db: DbSession,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[FieldRead]:
    return field_service.list(db, offset=offset, limit=limit)


@router.get("/{field_id}", response_model=FieldRead)
def get_field(field_id: UUID, db: DbSession) -> FieldRead:
    field = field_service.get(db, field_id)
    if field is None:
        not_found("Field")
    return field


@router.patch("/{field_id}", response_model=FieldRead)
def update_field(field_id: UUID, payload: FieldUpdate, db: DbSession) -> FieldRead:
    field = field_service.update(db, field_id, payload)
    if field is None:
        not_found("Field")
    return field


@router.delete("/{field_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_field(field_id: UUID, db: DbSession) -> Response:
    if not field_service.delete(db, field_id):
        not_found("Field")
    return Response(status_code=status.HTTP_204_NO_CONTENT)