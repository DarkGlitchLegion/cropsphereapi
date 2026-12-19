from models.field_crops import FieldCrops
from schemas.field_crops import FieldCropCreate, FieldCropUpdate
from services.base import CRUDService


field_crop_service = CRUDService[FieldCrops, FieldCropCreate, FieldCropUpdate](FieldCrops)