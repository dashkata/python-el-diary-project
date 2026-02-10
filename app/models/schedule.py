from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.schema import ForeignKey
from sqlalchemy.types import DateTime, String, Uuid
from app.database import Base


class Schedule(Base):
    __tablename__ = "schedule"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    file_path: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime)
    school_class_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("school_class.id", ondelete="CASCADE"))
