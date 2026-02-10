from datetime import date
from pydantic import BaseModel

from app.enums import Role


class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: Role
    date_of_birth: date


class LoginRequest(BaseModel):
    email: str
    password: str


class TokenData(BaseModel):
    user_id: str
