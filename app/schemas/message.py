from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from app.schemas.common import NestedUser


class MessageCreate(BaseModel):
    receiver_id: UUID
    message: str


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    sender: NestedUser
    receiver: NestedUser
    message: str
    created_at: datetime
