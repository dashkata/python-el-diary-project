from datetime import datetime
from uuid import uuid4, UUID
from sqlalchemy import String
from sqlalchemy.orm import mapped_column, relationship
from sqlalchemy.orm.base import Mapped
from sqlalchemy.schema import ForeignKey
from sqlalchemy.types import DateTime, Uuid
from app.database import Base


class Message(Base):
    __tablename__ = "message"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)

    created_at: Mapped[datetime] = mapped_column(DateTime)
    sender_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("user.id", ondelete="CASCADE"))
    receiver_id: Mapped[UUID] = mapped_column(Uuid, ForeignKey("user.id", ondelete="CASCADE"))
    message: Mapped[str] = mapped_column(String)

    sender: Mapped["User"] = relationship("User", foreign_keys=[sender_id], lazy="joined")
    receiver: Mapped["User"] = relationship("User", foreign_keys=[receiver_id], lazy="joined")
