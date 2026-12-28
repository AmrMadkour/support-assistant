from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

class TicketType(StrEnum):
    QUESTION = "question"
    COMPLAINT = "complaint"


class TicketStatus(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    CLOSED = "closed"
    CANCELLED = "cancelled"


class TicketCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1)
    type: TicketType


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketResponse(BaseModel):
    id: int
    message: str
    type: TicketType
    status: TicketStatus
    created_at: datetime
