from models.farms import Farms
from schemas.farms import FarmCreate, FarmUpdate
from services.base import CRUDService


farm_service = CRUDService[Farms, FarmCreate, FarmUpdate](
	Farms,
	geometry_fields={"boundary": "MULTIPOLYGON"},
)