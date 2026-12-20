import argparse

from sqlalchemy import select

from database.session import SessionLocal
from models.roles import Role
from models.user_roles import UserRole
from models.users import User


def bootstrap_first_admin(email: str) -> None:
    normalized_email = email.strip().lower()
    with SessionLocal() as db:
        admin_exists = db.scalar(
            select(UserRole.id)
            .join(Role, Role.id == UserRole.role_id)
            .where(Role.name == "admin")
            .limit(1)
        )
        if admin_exists is not None:
            raise RuntimeError("An admin already exists; use admin-managed role assignment")

        user = db.scalar(select(User).where(User.email.ilike(normalized_email)))
        if user is None:
            raise LookupError("Register the user before bootstrapping the first admin")

        role = db.scalar(select(Role).where(Role.name == "admin"))
        if role is None:
            raise RuntimeError("Run the database migration before bootstrapping an admin")

        db.add(UserRole(user_id=user.id, role_id=role.id))
        db.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Promote the first CropSphere admin")
    parser.add_argument("email", help="Email address of an already registered user")
    args = parser.parse_args()
    bootstrap_first_admin(args.email)
    print("The first administrator role has been assigned.")


if __name__ == "__main__":
    main()