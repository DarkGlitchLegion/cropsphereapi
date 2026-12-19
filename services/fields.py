from models.fields import Fields
from schemas.fields import FieldCreate, FieldUpdate
from services.base import CRUDService


field_service = CRUDService[Fields, FieldCreate, FieldUpdate](
	Fields,
	geometry_fields={"boundary": "POLYGON"},
)