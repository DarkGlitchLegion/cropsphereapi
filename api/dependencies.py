from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from database.session import get_db
from models.roles import Role
from models.user_roles import UserRole
from models.users import User
from services.auth import decode_access_token
from services.users import user_service


bearer_scheme = HTTPBearer(auto_error=False)
DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    db: DbSession,
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized

    user_id = decode_access_token(credentials.credentials)
    if user_id is None:
        raise unauthorized

    user = user_service.get(db, user_id)
    if user is None or user.is_active != "active":
        raise unauthorized
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def user_has_any_role(
    db: Session,
    user_id: UUID,
    role_names: tuple[str, ...],
) -> bool:
    if not role_names:
        return False
    statement = (
        select(UserRole.id)
        .join(Role, Role.id == UserRole.role_id)
        .where(UserRole.user_id == user_id, Role.name.in_(role_names))
        .limit(1)
    )
    return db.scalar(statement) is not None


def require_roles(*role_names: str):
    def dependency(user: CurrentUser, db: DbSession) -> User:
        if not user_has_any_role(db, user.id, role_names):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return user

    return dependency