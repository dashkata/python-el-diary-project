from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class ScheduleCreate(BaseModel):
    class_id: UUID
    file_path: str


class ScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    school_class_id: UUID
    file_path: str
    created_at: datetime
