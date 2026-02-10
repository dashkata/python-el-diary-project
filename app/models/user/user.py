from datetime import datetime, date
from enum import Enum
from uuid import UUID, uuid4

from sqlalchemy import Enum as SQLEnum, Uuid
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import Date, DateTime, String
from app.database import Base
from app.enums import Role


class User(Base):
    __tablename__ = "user"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String)
    role: Mapped[Role] = mapped_column(SQLEnum(Role))
    date_of_birth: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime)
