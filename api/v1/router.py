from fastapi import APIRouter, Depends

from api.dependencies import get_current_user
from api.routes.auth import router as auth_router
from api.routes.crop_types import router as crop_types_router
from api.routes.farms import router as farms_router
from api.routes.field_crops import router as field_crops_router
from api.routes.fields import router as fields_router
from api.routes.roles import router as roles_router
from api.routes.user_roles import router as user_roles_router
from api.routes.users import router as users_router


api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)

for router in (
    users_router,
    roles_router,
    user_roles_router,
    farms_router,
    fields_router,
    crop_types_router,
    field_crops_router,
):
    api_router.include_router(router, dependencies=[Depends(get_current_user)])