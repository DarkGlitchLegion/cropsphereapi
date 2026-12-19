from models.roles import Role
from schemas.roles import RoleCreate, RoleUpdate
from services.base import CRUDService


role_service = CRUDService[Role, RoleCreate, RoleUpdate](Role)