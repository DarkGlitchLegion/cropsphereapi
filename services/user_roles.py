from models.user_roles import UserRole
from schemas.user_roles import UserRoleCreate, UserRoleUpdate
from services.base import CRUDService


user_role_service = CRUDService[UserRole, UserRoleCreate, UserRoleUpdate](UserRole)