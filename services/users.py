from models.roles import Role
from models.user_roles import UserRole
from models.users import User
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from schemas.users import UserCreate, UserUpdate
from services.base import ConflictError, CRUDService
from services.auth import hash_password


class UserService(CRUDService[User, UserCreate, UserUpdate]):
	def create(self, db: Session, data: UserCreate) -> User:
		farmer_role = db.scalar(select(Role).where(Role.name == "farmer"))
		if farmer_role is None:
			raise RuntimeError("The initial roles migration must run before registration")

		values = data.model_dump(exclude={"password"})
		values["password_hash"] = hash_password(data.password)
		user = self.model(**values)
		try:
			db.add(user)
			db.flush()
			db.add(UserRole(user_id=user.id, role_id=farmer_role.id))
			self._commit(db, user)
		except IntegrityError as error:
			db.rollback()
			raise ConflictError(
				"The requested change conflicts with existing records."
			) from error
		return user


user_service = UserService(User)