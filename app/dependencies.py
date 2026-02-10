from typing import Annotated
from uuid import UUID
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from fastapi.security import OAuth2PasswordBearer

from app.models.user.user import User
from app.security import decode_access_token


DB = Annotated[Session, Depends(get_db)]
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    token_data = decode_access_token(token)

    if not token_data:
        raise HTTPException(status_code=401, detail="Wrong credentials!")

    user_id = UUID(token_data.user_id)

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=401, detail="Wrong credentials!")

    return user
