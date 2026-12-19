from typing import NoReturn

from fastapi import HTTPException, status

from api.dependencies import DbSession


def not_found(resource: str) -> NoReturn:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"{resource} not found",
    )