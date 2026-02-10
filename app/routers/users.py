from datetime import datetime, timezone
from uuid import UUID
from fastapi import APIRouter, HTTPException, Depends

from app.dependencies import DB, get_current_user
from app.enums import Role
from app.models.user.user import User
from app.models.user.teacher import Teacher
from app.models.user.director import Director
from app.models.user.admin import Admin
from app.models.audit_log import AuditAction
from app.schemas.user import UpdateUser, UserCreate, UserResponse
from app.security import get_password_hash
from app.services.audit import log_action


router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserResponse)
def create_user(
    user_data: UserCreate, db: DB, current_user: User = Depends(get_current_user)
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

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
    db.flush()

    if user_data.role == Role.TEACHER:
        db.add(Teacher(user_id=db_user.id))
    elif user_data.role == Role.DIRECTOR:
        db.add(Director(user_id=db_user.id))
    elif user_data.role == Role.ADMIN:
        db.add(Admin(user_id=db_user.id))

    log_action(
        db,
        current_user.id,
        AuditAction.CREATE,
        "user",
        str(db_user.id),
        f"Created user {db_user.email} with role {db_user.role.value}",
    )
    db.commit()
    db.refresh(db_user)

    return db_user


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: UUID, db: DB, current_user: User = Depends(get_current_user)):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.get("/", response_model=list[UserResponse])
def get_users(db: DB, current_user: User = Depends(get_current_user)):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")
    return db.query(User).all()


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: UUID,
    user_data: UpdateUser,
    db: DB,
    current_user: User = Depends(get_current_user),
):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = user_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(user, field, value)

    log_action(
        db,
        current_user.id,
        AuditAction.UPDATE,
        "user",
        str(user_id),
        f"Updated user fields: {list(update_data.keys())}",
    )
    db.commit()
    db.refresh(user)

    return user


@router.delete("/{user_id}")
def delete_user(user_id: UUID, db: DB, current_user: User = Depends(get_current_user)):
    if current_user.role != Role.ADMIN:
        raise HTTPException(status_code=403, detail="Admin only")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    log_action(
        db,
        current_user.id,
        AuditAction.DELETE,
        "user",
        str(user_id),
        f"Deleted user {user.email}",
    )
    db.delete(user)
    db.commit()

    return {"message": "User deleted"}
