from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.schema import ForeignKey
from sqlalchemy.types import DateTime, Integer, String, Uuid
from app.database import Base


class SchoolClass(Base):
    __tablename__ = "school_class"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    grade_level: Mapped[int] = mapped_column(Integer)
    class_group: Mapped[str] = mapped_column(String)
    teacher_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("teacher.id", ondelete="CASCADE"))

    teacher: Mapped["Teacher"] = relationship("Teacher", lazy="joined")
