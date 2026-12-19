from typing import Annotated, NoReturn

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from database.session import get_db


DbSession = Annotated[Session, Depends(get_db)]


def not_found(resource: str) -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{resource} not found",
    )