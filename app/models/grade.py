from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import CheckConstraint, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import DateTime, Float, Integer, String, Uuid
from app.database import Base


class Grade(Base):
    __tablename__ = "grade"

    __table_args__ = (
        CheckConstraint("value >= 2 AND value <= 6", name="valid_grade_value"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    value: Mapped[float] = mapped_column(
        Float,
    )
    student_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("student.id", ondelete="CASCADE"))
    subject_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("subject.id", ondelete="CASCADE"))
    teacher_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("teacher.id", ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(DateTime)

    student: Mapped["Student"] = relationship("Student", lazy="joined")
    subject: Mapped["Subject"] = relationship("Subject", lazy="joined")
    teacher: Mapped["Teacher"] = relationship("Teacher", lazy="joined")
