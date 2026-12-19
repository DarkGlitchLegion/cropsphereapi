from models.users import User
from schemas.users import UserCreate, UserUpdate
from services.base import CRUDService
from services.auth import hash_password


class UserService(CRUDService[User, UserCreate, UserUpdate]):
	def create(self, db, data: UserCreate) -> User:
		values = data.model_dump(exclude={"password"})
		values["password_hash"] = hash_password(data.password)
		user = self.model(**values)
		db.add(user)
		self._commit(db, user)
		return user


user_service = UserService(User)