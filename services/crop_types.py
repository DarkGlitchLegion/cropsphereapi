from models.crop_types import CropType
from schemas.crop_types import CropTypeCreate, CropTypeUpdate
from services.base import CRUDService


crop_type_service = CRUDService[CropType, CropTypeCreate, CropTypeUpdate](CropType)