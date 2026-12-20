from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from api.dependencies import require_roles
from api.routes.common import DbSession, not_found
from schemas.user_roles import UserRoleCreate, UserRoleRead, UserRoleUpdate
from services import user_role_service


router = APIRouter(
    prefix="/user-roles",
    tags=["user roles"],
    dependencies=[Depends(require_roles("admin"))],
)


@router.post("/", response_model=UserRoleRead, status_code=status.HTTP_201_CREATED)
def create_user_role(payload: UserRoleCreate, db: DbSession) -> UserRoleRead:
    return user_role_service.create(db, payload)


@router.get("/", response_model=list[UserRoleRead])
def list_user_roles(
    db: DbSession,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[UserRoleRead]:
    return user_role_service.list(db, offset=offset, limit=limit)


@router.get("/{user_role_id}", response_model=UserRoleRead)
def get_user_role(user_role_id: UUID, db: DbSession) -> UserRoleRead:
    user_role = user_role_service.get(db, user_role_id)
    if user_role is None:
        not_found("User role")
    return user_role


@router.patch("/{user_role_id}", response_model=UserRoleRead)
def update_user_role(
    user_role_id: UUID,
    payload: UserRoleUpdate,
    db: DbSession,
) -> UserRoleRead:
    user_role = user_role_service.update(db, user_role_id, payload)
    if user_role is None:
        not_found("User role")
    return user_role


@router.delete("/{user_role_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_role(user_role_id: UUID, db: DbSession) -> Response:
    if not user_role_service.delete(db, user_role_id):
        not_found("User role")
    return Response(status_code=status.HTTP_204_NO_CONTENT)