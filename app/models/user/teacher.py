from uuid import UUID, uuid4
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid
from app.database import Base


class Teacher(Base):
    __tablename__ = "teacher"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("user.id", ondelete="CASCADE"))

    user: Mapped["User"] = relationship("User", lazy="joined")
    classes: Mapped[list["SchoolClass"]] = relationship(
        "SchoolClass", secondary="teacher_class", lazy="joined"
    )
