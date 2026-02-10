from sqlalchemy import UUID
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm.base import Mapped
from sqlalchemy.sql.schema import ForeignKey
from sqlalchemy.types import Uuid
from app.database import Base


class TeacherSubject(Base):
    __tablename__ = "teacher_subject"

    teacher_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("teacher.id", ondelete="CASCADE"), primary_key=True
    )
    subject_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("subject.id", ondelete="CASCADE"), primary_key=True
    )
