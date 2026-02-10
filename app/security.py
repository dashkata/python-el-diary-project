from datetime import datetime, timedelta, timezone
import os
from fastapi import HTTPException, status
from pwdlib import PasswordHash
from jose import JWTError, jwt

from app.schemas.auth import TokenData


SECRET_KEY = os.getenv("SECRET_KEY", "default-secret-key-for-development")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24

hasher = PasswordHash.recommended()


def get_password_hash(password):
    return hasher.hash(password)


def verify_password(password, hashed_password):
    return hasher.verify(password, hashed_password)


def create_access_token(data: dict) -> str:
    to_encode = data.copy()

    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt: str = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def decode_access_token(token: str):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        token_data = TokenData(user_id=user_id)
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    return token_data
