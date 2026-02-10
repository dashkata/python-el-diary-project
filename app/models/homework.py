from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.schema import ForeignKey
from sqlalchemy.types import DateTime, String, Uuid
from app.database import Base


class Homework(Base):

    __tablename__ = "homework"
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    subject_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("subject.id", ondelete="CASCADE"))
    teacher_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("teacher.id", ondelete="CASCADE"))
    class_id: Mapped[UUID | None] = mapped_column(
        Uuid, ForeignKey("school_class.id", ondelete="CASCADE"), nullable=True
    )
    due_date: Mapped[datetime] = mapped_column(DateTime)
    created_at: Mapped[datetime] = mapped_column(DateTime)

    subject: Mapped["Subject"] = relationship("Subject", lazy="joined")
    teacher: Mapped["Teacher"] = relationship("Teacher", lazy="joined")
    school_class: Mapped["SchoolClass"] = relationship("SchoolClass", lazy="joined")
