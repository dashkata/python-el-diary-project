from sqlalchemy import UUID
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm.base import Mapped
from sqlalchemy.sql.schema import ForeignKey
from sqlalchemy.types import Uuid
from app.database import Base


class TeacherClass(Base):
    __tablename__ = "teacher_class"

    teacher_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("teacher.id", ondelete="CASCADE"), primary_key=True
    )
    school_class_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("school_class.id", ondelete="CASCADE"), primary_key=True
    )
