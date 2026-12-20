from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status

from api.dependencies import require_roles
from api.routes.common import DbSession, not_found
from schemas.crop_types import CropTypeCreate, CropTypeRead, CropTypeUpdate
from services import crop_type_service


router = APIRouter(prefix="/crop-types", tags=["crop types"])


@router.post(
    "/",
    response_model=CropTypeRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles("admin"))],
)
def create_crop_type(payload: CropTypeCreate, db: DbSession) -> CropTypeRead:
    return crop_type_service.create(db, payload)


@router.get("/", response_model=list[CropTypeRead])
def list_crop_types(
    db: DbSession,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=100, ge=1, le=100),
) -> list[CropTypeRead]:
    return crop_type_service.list(db, offset=offset, limit=limit)


@router.get("/{crop_type_id}", response_model=CropTypeRead)
def get_crop_type(crop_type_id: UUID, db: DbSession) -> CropTypeRead:
    crop_type = crop_type_service.get(db, crop_type_id)
    if crop_type is None:
        not_found("Crop type")
    return crop_type


@router.patch(
    "/{crop_type_id}",
    response_model=CropTypeRead,
    dependencies=[Depends(require_roles("admin"))],
)
def update_crop_type(
    crop_type_id: UUID,
    payload: CropTypeUpdate,
    db: DbSession,
) -> CropTypeRead:
    crop_type = crop_type_service.update(db, crop_type_id, payload)
    if crop_type is None:
        not_found("Crop type")
    return crop_type


@router.delete(
    "/{crop_type_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles("admin"))],
)
def delete_crop_type(crop_type_id: UUID, db: DbSession) -> Response:
    if not crop_type_service.delete(db, crop_type_id):
        not_found("Crop type")
    return Response(status_code=status.HTTP_204_NO_CONTENT)