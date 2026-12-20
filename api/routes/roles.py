from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from api.dependencies import require_roles
from api.routes.common import DbSession, not_found
from schemas.roles import RoleCreate, RoleRead, RoleUpdate
from services import role_service


router = APIRouter(
    prefix="/roles",
    tags=["roles"],
    dependencies=[Depends(require_roles("admin"))],
)


@router.post("/", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
def create_role(payload: RoleCreate, db: DbSession) -> RoleRead:
    return role_service.create(db, payload)


@router.get("/", response_model=list[RoleRead])
def list_roles(
    db: DbSession,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[RoleRead]:
    return role_service.list(db, offset=offset, limit=limit)


@router.get("/{role_id}", response_model=RoleRead)
def get_role(role_id: UUID, db: DbSession) -> RoleRead:
    role = role_service.get(db, role_id)
    if role is None:
        not_found("Role")
    return role


@router.patch("/{role_id}", response_model=RoleRead)
def update_role(role_id: UUID, payload: RoleUpdate, db: DbSession) -> RoleRead:
    role = role_service.update(db, role_id, payload)
    if role is None:
        not_found("Role")
    return role


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_role(role_id: UUID, db: DbSession) -> Response:
    if not role_service.delete(db, role_id):
        not_found("Role")
    return Response(status_code=status.HTTP_204_NO_CONTENT)