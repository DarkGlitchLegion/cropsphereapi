from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from api.dependencies import require_roles
from api.routes.common import DbSession, not_found
from schemas.users import UserCreate, UserRead, UserUpdate
from services import user_service


router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(require_roles("admin"))],
)


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: DbSession) -> UserRead:
    return user_service.create(db, payload)


@router.get("/", response_model=list[UserRead])
def list_users(
    db: DbSession,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[UserRead]:
    return user_service.list(db, offset=offset, limit=limit)


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: UUID, db: DbSession) -> UserRead:
    user = user_service.get(db, user_id)
    if user is None:
        not_found("User")
    return user


@router.patch("/{user_id}", response_model=UserRead)
def update_user(user_id: UUID, payload: UserUpdate, db: DbSession) -> UserRead:
    user = user_service.update(db, user_id, payload)
    if user is None:
        not_found("User")
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID, db: DbSession) -> Response:
    if not user_service.delete(db, user_id):
        not_found("User")
    return Response(status_code=status.HTTP_204_NO_CONTENT)