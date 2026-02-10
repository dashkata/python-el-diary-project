from datetime import date, datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

from app.enums import Role


class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: Role
    date_of_birth: date


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
    role: Role
    date_of_birth: date
    created_at: datetime


class UpdateUser(BaseModel):
    name: str | None = None
    email: str | None = None
