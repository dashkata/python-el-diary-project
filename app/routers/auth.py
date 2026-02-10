from datetime import datetime, timezone
from fastapi import Depends, HTTPException
from fastapi.routing import APIRouter

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.user.user import User
from app.schemas.auth import LoginRequest, RegisterRequest
from app.schemas.user import UserResponse
from app.security import create_access_token, get_password_hash, verify_password


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse)
def create_user(user_data: RegisterRequest, db: DB):
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    if user_data.role not in [Role.STUDENT, Role.PARENT]:
        raise HTTPException(
            status_code=400, detail="Can only register as student or parent"
        )

    password_hash = get_password_hash(user_data.password)

    db_user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=password_hash,
        role=user_data.role,
        date_of_birth=user_data.date_of_birth,
        created_at=datetime.now(timezone.utc),
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


@router.post("/login")
def login(login_data: LoginRequest, db: DB):
    user = db.query(User).filter(User.email == login_data.email).first()

    if not user:
        raise HTTPException(status_code=401, detail="Wrong credentials")

    if not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Wrong credentials")

    token = create_access_token({"sub": str(user.id), "role": user.role.value})

    return {"token": token}


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "name": current_user.name,
        "role": current_user.role.value,
    }
