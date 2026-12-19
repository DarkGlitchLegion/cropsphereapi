from models.users import User
from schemas.users import UserCreate, UserUpdate
from services.base import CRUDService


user_service = CRUDService[User, UserCreate, UserUpdate](User)