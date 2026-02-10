from sqlalchemy import UUID
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm.base import Mapped
from sqlalchemy.sql.schema import ForeignKey
from sqlalchemy.types import Uuid
from app.database import Base


class StudentParent(Base):
    __tablename__ = "student_parent"

    student_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("student.id", ondelete="CASCADE"), primary_key=True
    )
    parent_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("parent.id", ondelete="CASCADE"), primary_key=True
    )
