from datetime import datetime, date
from uuid import UUID, uuid4
from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.schema import ForeignKey
from sqlalchemy.types import Date, Uuid
from app.database import Base


class Absence(Base):
    __tablename__ = "absence"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    student_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("student.id", ondelete="CASCADE"))
    subject_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("subject.id", ondelete="CASCADE"))
    teacher_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("teacher.id", ondelete="CASCADE"))
    date: Mapped[date] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime)

    student: Mapped["Student"] = relationship("Student", lazy="joined")
    subject: Mapped["Subject"] = relationship("Subject", lazy="joined")
    teacher: Mapped["Teacher"] = relationship("Teacher", lazy="joined")
