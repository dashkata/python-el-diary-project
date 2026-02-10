from uuid import UUID, uuid4
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid
from app.database import Base


class Student(Base):
    __tablename__ = "student"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("user.id", ondelete="CASCADE"))
    class_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("school_class.id", ondelete="CASCADE"))

    user: Mapped["User"] = relationship("User", lazy="joined")
    school_class: Mapped["SchoolClass"] = relationship("SchoolClass", lazy="joined")
