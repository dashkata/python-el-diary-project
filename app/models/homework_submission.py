from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import DateTime, ForeignKey, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import String, Uuid
from app.database import Base


class HomeworkSubmission(Base):
    __tablename__ = "homework_submission"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    student_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("student.id", ondelete="CASCADE"))
    homework_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("homework.id", ondelete="CASCADE"))
    file_path: Mapped[str] = mapped_column(String(500))
    grade: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime)

    student: Mapped["Student"] = relationship("Student", lazy="joined")
    homework: Mapped["Homework"] = relationship("Homework", lazy="joined")
