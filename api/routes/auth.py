from fastapi import APIRouter, HTTPException, status

from api.dependencies import CurrentUser, DbSession
from schemas.auth import LoginRequest, TokenRead
from schemas.users import UserCreate, UserRead
from services.auth import authenticate_user, create_access_token
from services import user_service


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: DbSession) -> UserRead:
    return user_service.create(db, payload)


@router.post("/login", response_model=TokenRead)
def login(payload: LoginRequest, db: DbSession) -> TokenRead:
    user = authenticate_user(db, payload.email, payload.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenRead(
        access_token=create_access_token(user.id),
        token_type="bearer",
    )


@router.get("/me", response_model=UserRead)
def read_current_user(user: CurrentUser) -> UserRead:
    return user